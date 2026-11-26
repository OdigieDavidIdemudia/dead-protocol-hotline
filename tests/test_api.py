"""Smoke tests for the app surface."""

from __future__ import annotations

from fastapi.testclient import TestClient

from hotline.main import create_app, wire


def test_health_reports_fixtures_and_replay_mode():
    client = TestClient(create_app())
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["mode"] == "replay-only"
    assert body["fixtures"]["count"] >= 4


def test_landing_renders_the_sample_exchange():
    client = TestClient(create_app())
    response = client.get("/")
    assert response.status_code == 200
    html = response.text
    assert "still open" in html
    assert "gopher:70" in html
    assert "Raw transcript" in html
    assert "Decoded menu" in html
    assert "Todo" not in html


def test_landing_shows_control_characters_instead_of_invisible_bytes():
    client = TestClient(create_app())
    html = client.get("/").text
    assert "␍␊" in html
    assert "⇥" in html


def test_landing_marks_the_terminator():
    client = TestClient(create_app())
    html = client.get("/").text
    assert "period" in html.lower()


def test_wire_filter_makes_separators_visible():
    assert wire("a\tb\r\n") == "a⇥b␍␊"


def test_wire_renders_cr_lf_tab_as_distinct_visible_glyphs():
    cr, lf, tab = "\u240d", "\u240a", "\u21e5"
    assert len({cr, lf, tab}) == 3
    assert wire("x\ry\nz\t") == f"x{cr}y{lf}z{tab}"
    rendered = wire("1Root\t/\tgopher\t70\r\n.\r\n")
    assert "\r" not in rendered and "\n" not in rendered and "\t" not in rendered
    assert rendered.count(cr + lf) == 2
    assert rendered.count(tab) == 3


def test_landing_exposes_the_player_and_sound_controls():
    client = TestClient(create_app())
    html = client.get("/").text
    assert 'id="play-sample"' in html
    assert 'id="sound-toggle"' in html
    assert 'aria-live="polite"' in html
    assert 'data-term="true"' in html
    assert 'id="stage"' in html


def test_intro_prototype_renders_every_persona():
    client = TestClient(create_app())
    response = client.get("/intro")
    assert response.status_code == 200
    html = response.text
    for name in ("The Night Operator", "The Archivist", "The Exorcist", "The Speedrunner"):
        assert name in html
    assert "Who's on the line tonight?" in html
    assert 'id="narrator-toggle"' in html
    assert 'id="music-toggle"' in html
    assert "/static/audio/operator-01.mp3" in html


def test_unknown_path_is_a_404():
    client = TestClient(create_app())
    assert client.get("/app").status_code == 404

def test_workspace_page_renders():
    client = TestClient(create_app())
    response = client.get("/workspace")
    assert response.status_code == 200
    assert 'id="run-form"' in response.text
    assert "gopher" in response.text


def test_replay_root_returns_annotated_transcript():
    client = TestClient(create_app())
    response = client.post("/api/replay", json={"host": "gopher", "port": 70, "selector": ""})
    assert response.status_code == 200
    body = response.json()
    assert body["fixture"]["id"] == "archive-root"
    assert body["fixture"]["outcome"] == "ok"
    assert len(body["items"]) >= 5
    assert {item["category"] for item in body["items"]} >= {"info", "menu", "text", "search"}
    assert body["summary"]["terminated"] is True
    assert any(step["is_terminator"] for step in body["steps"])


def test_replay_unknown_target_is_a_structured_404():
    client = TestClient(create_app())
    response = client.post("/api/replay", json={"host": "nowhere.example", "port": 70, "selector": "/x"})
    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "no_fixture"
    assert body["targets"]


def test_replay_rejects_a_selector_that_carries_crlf():
    client = TestClient(create_app())
    response = client.post("/api/replay", json={"host": "gopher", "port": 70, "selector": "/a\r\n/b"})
    assert response.status_code == 422
    assert response.json()["error"]["field"] == "selector"

def test_cli_fetch_replay_returns_annotated_exchange():
    from hotline.cli import fetch_replay

    client = TestClient(create_app())
    status, body = fetch_replay(client, "gopher", 70, "")
    assert status == 200
    assert body["fixture"]["id"] == "archive-root"
    assert body["fixture"]["provenance"].endswith("Not a packet capture.")


def test_cli_fetch_replay_reports_unknown_target():
    from hotline.cli import fetch_replay

    client = TestClient(create_app())
    status, body = fetch_replay(client, "nowhere.invalid", 70, "")
    assert status == 404
    assert body["error"]["code"] == "no_fixture"


def test_cli_sessions_helpers_round_trip(tmp_path):
    import dataclasses

    from hotline.cli import demo_headers
    from hotline.config import get_settings

    client = TestClient(create_app(dataclasses.replace(get_settings(), db_path=tmp_path / "cli.db")))
    headers = demo_headers(client)
    made = client.post(
        "/api/items",
        json={"title": "From CLI", "host": "gopher", "port": 70, "selector": ""},
        headers=headers,
    ).json()
    client.post(f"/api/items/{made['id']}/run", headers=headers)
    items = client.get("/api/items", headers=headers).json()["items"]
    assert [i["title"] for i in items] == ["From CLI"]
