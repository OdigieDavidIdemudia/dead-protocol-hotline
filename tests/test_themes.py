"""The shipped score is synthesized; the Suno files were removed from the submission."""

from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from hotline.main import create_app

ROOT = Path(__file__).resolve().parent.parent
MUSIC = ROOT / "hotline" / "static" / "audio" / "music"
TITLES = (
    "The Line Is Still Open",
    "Every Byte a Burial Ground",
    "Do Not Trust the Info Line",
    "Any% No Browser",
)


def _client() -> TestClient:
    return TestClient(create_app())


def _persona_json(html: str) -> list[dict]:
    match = re.search(
        r'<script id="persona-data" type="application/json">(.*?)</script>', html, re.S
    )
    assert match, "persona-data block missing"
    return json.loads(match.group(1))


def test_the_standalone_songs_page_is_gone():
    assert _client().get("/songs").status_code == 404


def test_nav_points_at_the_story_not_a_songs_tab():
    html = _client().get("/").text
    assert 'href="/intro"' in html
    assert 'href="/songs"' not in html


def test_persona_modules_do_not_ship_a_suno_player():
    html = _client().get("/intro").text
    assert "persona__theme" not in html
    for title in TITLES:
        assert title not in html


def test_workspace_persona_data_has_no_theme_object():
    html = _client().get("/workspace").text
    for persona in _persona_json(html):
        assert "theme" not in persona


def test_no_suno_audio_files_ship():
    assert not MUSIC.exists() or not list(MUSIC.glob("*.mp3"))


def test_music_script_has_no_track_paths():
    js = _client().get("/static/music.js").text
    assert "/static/audio/music/" not in js
    assert "const TRACKS = {}" in js
    assert "hotline:narrate-start" in js


def test_voice_dispatches_narration_events():
    js = _client().get("/static/voice.js").text
    assert "hotline:narrate-start" in js
    assert "hotline:narrate-end" in js
