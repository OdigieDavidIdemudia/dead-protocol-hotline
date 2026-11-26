"""Tests for the replay transport and the honesty rules around fixtures."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from hotline.protocol import parse_response
from hotline.services.fixtures import (
    Fixture,
    NoFixture,
    ReplayTransport,
    load_fixtures,
    load_transport,
)

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "gopher"


@pytest.fixture(scope="module")
def fixtures() -> list[Fixture]:
    return load_fixtures(FIXTURES)


@pytest.fixture(scope="module")
def transport() -> ReplayTransport:
    return load_transport(FIXTURES)


def test_the_demo_ships_fixtures(fixtures: list[Fixture]):
    assert len(fixtures) >= 4


def test_every_fixture_declares_provenance(fixtures: list[Fixture]):
    for fixture in fixtures:
        assert fixture.provenance.strip(), f"{fixture.id} has no provenance"
        if fixture.source == "authored":
            assert "not a packet capture" in fixture.provenance.lower(), (
                f"{fixture.id} is authored but its provenance does not say so"
            )


def test_every_fixture_has_annotated_steps(fixtures: list[Fixture]):
    for fixture in fixtures:
        assert fixture.steps, f"{fixture.id} explains nothing"
        for step in fixture.steps:
            assert step.direction in {"client", "server", "transport"}
            assert step.note.strip(), f"{fixture.id} has an unannotated step"


def test_exact_target_resolves(transport: ReplayTransport):
    fixture = transport.fetch("gopher", 70, "/how-gopher-works.txt")
    assert fixture.id == "how-gopher-works"
    assert fixture.outcome == "ok"


def test_root_selector_resolves(transport: ReplayTransport):
    fixture = transport.fetch("gopher", 70, "")
    assert fixture.selector == ""
    assert "Welcome" in fixture.response


def test_host_matching_is_case_and_space_insensitive(transport: ReplayTransport):
    assert transport.fetch("  GOPHER ", 70, "").id == "archive-root"


def test_prefix_fixture_answers_queries(transport: ReplayTransport):
    fixture = transport.fetch("gopher", 70, "/search\tprotocol")
    assert fixture.id == "archive-search"


def test_unknown_target_raises_no_fixture(transport: ReplayTransport):
    with pytest.raises(NoFixture) as excinfo:
        transport.fetch("nowhere.example", 70, "/nothing")
    assert excinfo.value.code == "no_fixture"
    assert "(root)" not in str(excinfo.value)


def test_error_fixture_carries_a_structured_error(transport: ReplayTransport):
    fixture = transport.fetch("cold.example", 70, "")
    assert fixture.is_error is True
    assert fixture.error["code"] == "fixture_timeout"
    assert fixture.response == ""


def test_fixture_targets_are_listed_for_the_ui(transport: ReplayTransport):
    targets = transport.targets()
    assert {target["fixture_id"] for target in targets} >= {"archive-root", "cold-host"}
    assert all({"host", "port", "selector"} <= set(target) for target in targets)


def test_replay_is_deterministic(transport: ReplayTransport):
    first = transport.fetch("gopher", 70, "")
    second = transport.fetch("gopher", 70, "")
    assert first.response.encode("utf-8") == second.response.encode("utf-8")


def test_duplicate_exact_targets_are_rejected():
    def make(fixture_id: str) -> Fixture:
        return Fixture(
            id=fixture_id,
            label="duplicate",
            source="authored",
            provenance="not a packet capture",
            host="gopher",
            port=70,
            outcome="ok",
            selector="/same",
            response=".\r\n",
        )

    with pytest.raises(ValueError, match="duplicate exact target"):
        ReplayTransport([make("a"), make("b")])


_FORBIDDEN_MODULES = {"socket", "ssl", "http", "urllib", "requests", "httpx", "aiohttp"}
_FORBIDDEN_CALLS = {"open_connection", "create_connection"}


def _network_violations(source: str, name: str) -> list[str]:
    found: list[str] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] in _FORBIDDEN_MODULES:
                    found.append(f"{name}:{node.lineno} imports {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and (node.module or "").split(".")[0] in _FORBIDDEN_MODULES:
                found.append(f"{name}:{node.lineno} imports from {node.module}")
        elif isinstance(node, ast.Attribute) and node.attr in _FORBIDDEN_CALLS:
            found.append(f"{name}:{node.lineno} uses {node.attr}")
        elif isinstance(node, ast.Name) and node.id in _FORBIDDEN_CALLS:
            found.append(f"{name}:{node.lineno} uses {node.id}")
    return found


def test_network_scan_catches_what_it_should():
    assert _network_violations("import socket", "x")
    assert _network_violations("from urllib.request import urlopen", "x")
    assert _network_violations("import http.client", "x")
    assert _network_violations("import asyncio\nasyncio.open_connection('h', 1)", "x")
    assert not _network_violations("import json\nx = 'import socket'", "x")


def test_transport_and_protocol_contain_no_network_code():
    """The 'no live third-party data' claim is enforced by the source itself."""
    roots = [
        Path(__file__).resolve().parent.parent / "hotline" / "protocol",
        FIXTURES.parent.parent / "hotline" / "services",
    ]
    violations: list[str] = []
    for root in roots:
        for path in root.rglob("*.py"):
            violations.extend(_network_violations(path.read_text(encoding="utf-8"), path.name))
    assert not violations, violations


def test_fixture_menu_lines_and_server_steps(fixtures: list[Fixture]):
    for fixture in fixtures:
        parsed = parse_response(fixture.response)
        if parsed.kind == "menu":
            for line in fixture.response.split("\r\n")[:-2]:
                assert line.count("\t") == 3, f"{fixture.id}: {line!r} is not a 4-field line"

        # Server steps are ordered, contiguous slices of the recorded response.
        cursor = 0
        for step in fixture.steps:
            if step.direction != "server":
                continue
            index = fixture.response.find(step.raw, cursor)
            assert index >= 0, f"{fixture.id}: server step is not an ordered slice: {step.raw!r}"
            cursor = index + len(step.raw)


def test_dot_stuffing_fixture_unstuffs_to_the_real_text(transport: ReplayTransport):
    fixture = transport.fetch("gopher", 70, "/dot-stuffing.txt")
    parsed = parse_response(fixture.response)
    assert parsed.terminated is True
    assert parsed.issues == []
    assert "." in parsed.text_lines
    assert ".hidden-file" in parsed.text_lines
    assert len(parsed.text_lines) == 5