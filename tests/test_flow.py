"""The first-visit path: landing -> intro -> workspace, and persona memory wiring."""

from __future__ import annotations

import json
import re

from fastapi.testclient import TestClient

from hotline.main import create_app
from hotline.personas import PERSONAS


def _client() -> TestClient:
    return TestClient(create_app())


def _persona_json(html: str) -> list[dict]:
    match = re.search(
        r'<script id="persona-data" type="application/json">(.*?)</script>', html, re.S
    )
    assert match, "persona-data block missing"
    return json.loads(match.group(1))


def test_landing_links_to_the_story_and_offers_a_reset():
    html = _client().get("/").text
    assert 'href="/intro"' in html
    assert 'href="/intro?reset=1"' in html


def test_intro_ends_in_the_workspace_and_loads_the_persona_store():
    html = _client().get("/intro").text
    assert 'id="enter" href="/workspace"' in html
    assert "/static/persona.js" in html
    assert 'id="welcome"' in html


def test_workspace_gets_the_persona_list_so_the_browser_can_validate_the_saved_id():
    html = _client().get("/workspace").text
    ids = [p["id"] for p in _persona_json(html)]
    assert ids == [p["id"] for p in PERSONAS]
    assert "/static/persona.js" in html
    assert 'id="ws-persona"' in html


def test_persona_script_is_served_and_checks_id_and_expiry():
    response = _client().get("/static/persona.js")
    assert response.status_code == 200
    js = response.text
    assert "TTL_MS" in js
    assert "find((p) => p.id === saved.id)" in js


def test_every_persona_has_a_step_rule_and_no_clock():
    for persona in PERSONAS:
        assert isinstance(persona["step_limit"], int) and persona["step_limit"] >= 0
        assert isinstance(persona["needs_dossier"], bool)
        assert not re.fullmatch(r"\d+\s*(s|sec|seconds?|m|min)", persona["stat_value"])
        if persona["step_limit"]:
            assert persona["stat_value"] == f"{persona['step_limit']} steps"


def test_workspace_has_the_mission_panel_and_script():
    client = _client()
    html = client.get("/workspace").text
    for marker in ('id="mission"', 'id="m-dial-catalogue"', 'id="m-dial-hint"', 'id="m-restart"'):
        assert marker in html
    assert "/static/mission.js" in html
    assert client.get("/static/mission.js").status_code == 200


def test_the_server_hint_points_at_a_real_fixture():
    """mission.js lifts the hint from the type 3 bytes; the hint must resolve."""
    client = _client()
    gone = client.post(
        "/api/replay",
        json={"host": "gopher", "port": 70, "selector": "/old/catalogue.txt"},
    ).json()
    assert gone["fixture"]["outcome"] == "error"
    assert "Try /about instead" in gone["response"]

    about = client.post(
        "/api/replay", json={"host": "gopher", "port": 70, "selector": "/about"}
    )
    assert about.status_code == 200
    body = about.json()
    assert body["fixture"]["outcome"] == "ok"
    assert body["fixture"]["source"] == "authored"
    assert any(item["selector"] == "/old/catalogue.txt" for item in body["items"])

def test_captions_and_new_sound_cues_are_wired():
    client = _client()
    html = client.get("/workspace").text
    assert 'id="caption"' in html
    assert "/static/captions.js" in html
    sound = client.get("/static/sound.js").text
    for cue in ("handshake()", "win()", "drop()"):
        assert cue in sound
    captions = client.get("/static/captions.js").text
    assert "dial:" in captions and "thud:" in captions and "drop:" in captions

def test_switchboard_lamps_come_from_the_fixtures_the_server_lists():
    client = _client()
    html = client.get("/workspace").text
    assert 'id="board-lamps"' in html
    assert "/static/board.js" in html
    match = re.search(
        r'<script id="board-data" type="application/json">(.*?)</script>', html, re.S
    )
    assert match, "board-data block missing"
    targets = json.loads(match.group(1))
    assert len(targets) == client.get("/health").json()["fixtures"]["count"]
    ids = {t["fixture_id"] for t in targets}
    assert {"about", "gone-selector", "cold-host", "archive-root", "archive-search"} <= ids
    by_id = {t["fixture_id"]: t for t in targets}
    assert by_id["archive-search"]["match"] == "prefix"
    assert by_id["about"]["match"] == "exact"
    assert by_id["cold-host"]["outcome"] == "timeout"
    assert by_id["gone-selector"]["outcome"] == "error"


def test_workspace_ships_the_ghost_guide_and_the_polite_error():
    client = _client()
    html = client.get("/workspace").text
    assert 'id="mission-guide"' in html
    assert "guide__bubble" in html
    assert "sprite--ghost" in html

    mission = client.get("/static/mission.js").text
    assert "guideForState" in mission
    assert "The switchboard is cold." in mission
    assert "It left a path." in mission

    workspace = client.get("/static/workspace.js").text
    assert "The line is dead. It is also being polite." in workspace
    assert "is-glitch" in workspace


def test_workspace_ships_the_guide_and_glitch_css():
    css = _client().get("/static/app.css").text
    assert ".guide__bubble" in css
    assert "@keyframes guide-pulse" in css
    assert ".is-glitch" in css
    assert "@keyframes wire-glitch" in css