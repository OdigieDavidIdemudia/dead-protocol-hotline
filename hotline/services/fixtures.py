"""Replay transport: the only way this app reaches a server.

There is no socket code in the protocol or service layers, on purpose. A fixture is an
authored fixture (or, if one is ever added, a captured one) that is replayed byte-for-byte, which keeps the
demo deterministic and keeps the claim "no live third-party data" honest.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

Outcome = Literal["ok", "error", "timeout", "refused", "malformed"]
_DIRECTIONS = {"client", "server", "transport"}
_OUTCOMES: set[str] = {"ok", "error", "timeout", "refused", "malformed"}


class FixtureError(Exception):
    """A fixture file is unusable. This is a build error, not a user error."""

    def __init__(self, path: Path, message: str) -> None:
        super().__init__(f"{path.name}: {message}")
        self.path = path
        self.message = message


class NoFixture(Exception):
    """No authored fixture matches the requested target. A user-facing state."""

    code = "no_fixture"

    def __init__(self, host: str, port: int, selector: str) -> None:
        self.host = host
        self.port = port
        self.selector = selector
        shown = selector or "(root)"
        super().__init__(
            f"No authored fixture for {host}:{port} selector {shown!r}. "
            "This build only replays fixtures; try one of the listed targets."
        )

    def as_dict(self) -> dict[str, str]:
        return {"code": self.code, "message": str(self)}


@dataclass(frozen=True, slots=True)
class Step:
    direction: str
    raw: str
    note: str

    def as_dict(self) -> dict[str, str]:
        return {"direction": self.direction, "raw": self.raw, "note": self.note}


@dataclass(frozen=True, slots=True)
class Fixture:
    id: str
    label: str
    source: str
    provenance: str
    host: str
    port: int
    outcome: Outcome
    selector: str = ""
    selector_prefix: str = ""
    query: str | None = None
    response: str = ""
    steps: tuple[Step, ...] = ()
    error: dict[str, str] = field(default_factory=dict)
    path: Path | None = None

    @property
    def key(self) -> tuple[str, int, str]:
        return (self.host, self.port, self.selector)

    @property
    def is_error(self) -> bool:
        return self.outcome != "ok"

    def as_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "label": self.label,
            "source": self.source,
            "provenance": self.provenance,
            "host": self.host,
            "port": self.port,
            "selector": self.selector,
            "selector_prefix": self.selector_prefix,
            "query": self.query,
            "outcome": self.outcome,
            "response": self.response,
            "steps": [step.as_dict() for step in self.steps],
            "error": dict(self.error),
        }


def _require_str(data: dict[str, Any], field_name: str, path: Path) -> str:
    value = data.get(field_name)
    if not isinstance(value, str) or not value.strip():
        raise FixtureError(path, f"field {field_name!r} must be a non-empty string")
    return value


def _parse_steps(data: dict[str, Any], path: Path) -> tuple[Step, ...]:
    raw_steps = data.get("steps", [])
    if not isinstance(raw_steps, list):
        raise FixtureError(path, "field 'steps' must be a list")
    steps: list[Step] = []
    for index, entry in enumerate(raw_steps, start=1):
        if not isinstance(entry, dict):
            raise FixtureError(path, f"step {index} must be an object")
        direction = entry.get("direction")
        if direction not in _DIRECTIONS:
            raise FixtureError(
                path,
                f"step {index} direction must be one of {sorted(_DIRECTIONS)}, got {direction!r}",
            )
        raw = entry.get("raw", "")
        note = entry.get("note", "")
        if not isinstance(raw, str) or not isinstance(note, str):
            raise FixtureError(path, f"step {index} 'raw' and 'note' must be strings")
        steps.append(Step(direction=direction, raw=raw, note=note))
    return tuple(steps)


def load_fixture(path: Path) -> Fixture:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise FixtureError(path, f"invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise FixtureError(path, "top level must be an object")

    outcome = data.get("outcome", "ok")
    if outcome not in _OUTCOMES:
        raise FixtureError(path, f"outcome must be one of {sorted(_OUTCOMES)}")

    port = data.get("port")
    if not isinstance(port, int) or isinstance(port, bool) or not 1 <= port <= 65535:
        raise FixtureError(path, "field 'port' must be an integer in 1-65535")

    selector = data.get("selector", "")
    selector_prefix = data.get("selector_prefix", "")
    if not isinstance(selector, str) or not isinstance(selector_prefix, str):
        raise FixtureError(path, "'selector' and 'selector_prefix' must be strings")
    if "selector" not in data and not selector_prefix:
        raise FixtureError(path, "provide a 'selector' (empty string is the root menu) or 'selector_prefix'")

    response = data.get("response", "")
    if not isinstance(response, str):
        raise FixtureError(path, "'response' must be a string")
    if outcome == "ok" and not response:
        raise FixtureError(path, "a successful fixture needs a non-empty 'response'")

    error = data.get("error", {})
    if not isinstance(error, dict):
        raise FixtureError(path, "'error' must be an object")
    if outcome in {"timeout", "refused", "malformed"}:
        code = error.get("code")
        message = error.get("message")
        if not isinstance(code, str) or not code:
            raise FixtureError(path, f"a {outcome} fixture needs error.code")
        if not isinstance(message, str) or not message:
            raise FixtureError(path, f"a {outcome} fixture needs error.message")
    if outcome == "error" and not response:
        raise FixtureError(path, "a protocol error fixture needs the response carrying the error")

    source = data.get("source", "")
    if source not in {"authored", "captured"}:
        raise FixtureError(path, "'source' must be 'authored' or 'captured'")
    provenance = _require_str(data, "provenance", path)

    return Fixture(
        id=_require_str(data, "id", path),
        label=_require_str(data, "label", path),
        source=source,
        provenance=provenance,
        host=_require_str(data, "host", path).lower(),
        port=port,
        outcome=outcome,  # type: ignore[arg-type]
        selector=selector,
        selector_prefix=selector_prefix,
        query=data.get("query"),
        response=response,
        steps=_parse_steps(data, path),
        error={str(k): str(v) for k, v in error.items()},
        path=path,
    )


def load_fixtures(directory: Path) -> list[Fixture]:
    if not directory.is_dir():
        raise FixtureError(directory, "fixture directory does not exist")
    fixtures = [load_fixture(path) for path in sorted(directory.glob("*.json"))]
    if not fixtures:
        raise FixtureError(directory, "no fixtures found")
    seen: dict[str, Path] = {}
    for fixture in fixtures:
        if fixture.id in seen:
            raise FixtureError(
                fixture.path or directory,
                f"duplicate fixture id {fixture.id!r} (also in {seen[fixture.id].name})",
            )
        seen[fixture.id] = fixture.path or directory
    return fixtures


class ReplayTransport:
    """Resolve a target against authored fixtures.

    Exact selector matches win. A fixture may declare `selector_prefix` for
    index servers, where the real selector is the query typed after it.
    """

    def __init__(self, fixtures: list[Fixture]) -> None:
        self._fixtures = tuple(fixtures)
        self._exact: dict[tuple[str, int, str], Fixture] = {}
        for fixture in self._fixtures:
            if fixture.selector_prefix:
                continue
            key = (fixture.host, fixture.port, fixture.selector)
            if key in self._exact:
                raise ValueError(f"duplicate exact target in fixtures: {key}")
            self._exact[key] = fixture

    def __len__(self) -> int:
        return len(self._fixtures)

    @property
    def fixtures(self) -> tuple[Fixture, ...]:
        return self._fixtures

    def fetch(self, host: str, port: int, selector: str = "") -> Fixture:
        normalized_host = host.strip().lower()
        normalized_selector = selector.strip()
        exact = self._exact.get((normalized_host, port, normalized_selector))
        if exact is not None:
            return exact

        prefix_matches = [
            fixture
            for fixture in self._fixtures
            if fixture.selector_prefix
            and fixture.host == normalized_host
            and fixture.port == port
            and normalized_selector.startswith(fixture.selector_prefix)
        ]
        if prefix_matches:
            # Longest prefix is the most specific fixture.
            return max(prefix_matches, key=lambda f: len(f.selector_prefix))

        raise NoFixture(normalized_host, port, normalized_selector)

    def targets(self) -> list[dict[str, Any]]:
        """Everything the demo can dial, for the UI's suggestion list."""
        return [
            {
                "fixture_id": fixture.id,
                "label": fixture.label,
                "host": fixture.host,
                "port": fixture.port,
                "selector": fixture.selector or fixture.selector_prefix,
                "match": "prefix" if (not fixture.selector and fixture.selector_prefix) else "exact",
                "outcome": fixture.outcome,
                "source": fixture.source,
            }
            for fixture in self._fixtures
        ]


def load_transport(directory: Path) -> ReplayTransport:
    return ReplayTransport(load_fixtures(directory))
