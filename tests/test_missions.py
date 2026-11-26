"""Each operator has a data-driven mission; all four use the same Gopher fixtures."""

from __future__ import annotations

import json
import re

from fastapi.testclient import TestClient

from hotline.main import create_app
from hotline.personas import PERSONAS

TARGET = "gopher"
PORT = 70


def _client() -> TestClient:
    return TestClient(create_app())


def _persona_json(html: str) -> list[dict]:
    match = re.search(
        r'<script id="persona-data" type="application/json">(.*?)</script>', html, re.S
    )
    assert match, "persona-data block missing"
    return json.loads(match.group(1))


def test_every_operator_has_a_distinct_mission_target():
    targets = [persona["mission"]["target"] for persona in PERSONAS]
    assert len(set(targets)) == len(PERSONAS)


def test_every_mission_target_resolves_to_a_fixture():
    client = _client()
    for persona in PERSONAS:
        mission = persona["mission"]
        response = client.post(
            "/api/replay",
            json={"host": TARGET, "port": PORT, "selector": mission["target"]},
        )
        assert response.status_code == 200, persona["id"]
        body = response.json()
        if mission["follow_from_hint"]:
            assert body["fixture"]["outcome"] == "error", persona["id"]
            assert "/about" in body["response"], persona["id"]
        else:
            assert body["fixture"]["outcome"] == "ok", persona["id"]


def test_the_workspace_persona_data_carries_each_mission():
    html = _client().get("/workspace").text
    data = _persona_json(html)
    assert len(data) == len(PERSONAS)
    for persona in data:
        mission = persona["mission"]
        assert mission["title"]
        assert mission["target"]
        assert mission["target_cta"]
        assert "follow_from_hint" in mission


def test_the_workspace_mission_steps_are_dynamic():
    html = _client().get("/workspace").text
    for marker in (
        'id="m-target-step"',
        'id="m-target-selector"',
        'id="m-follow-step"',
        'id="m-dial-catalogue"',
        'id="m-dial-hint"',
    ):
        assert marker in html
