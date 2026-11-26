"""Segmenter, analyze and dossier tests."""

from __future__ import annotations

from fastapi.testclient import TestClient

from hotline.main import create_app
from hotline.protocol import (
    segment_line,
    segment_request,
    segment_response,
    split_lines,
)

MENU_LINE = "1About this archive\t/about\tgopher\t70\r\n"


def _kinds(segments):
    return [segment.kind for segment in segments]


def test_menu_line_is_cut_into_every_field():
    segments = segment_line(MENU_LINE)
    assert _kinds(segments) == [
        "type", "display", "tab", "selector", "tab", "host", "tab", "port", "crlf",
    ]
    assert [s.text for s in segments if s.kind in ("type", "selector", "host", "port")] == [
        "1", "/about", "gopher", "70",
    ]


def test_leading_dot_with_tabs_is_text_not_a_menu():
    segments = segment_line(".a\tb\tc\td\r\n")
    assert "type" not in _kinds(segments)
    assert any(segment.kind == "text" for segment in segments)


def test_segments_cover_the_line_exactly_once():
    for line in (MENU_LINE, ".\r\n", "..hidden dot\r\n", "plain\r\n", "no end"):
        segments = segment_line(line)
        assert "".join(s.text for s in segments) == line
        assert segments[0].start == 0
        for left, right in zip(segments, segments[1:]):
            assert left.end == right.start
        assert segments[-1].end == len(line)


def test_terminator_and_dot_stuffing_are_labelled():
    assert _kinds(segment_line(".\r\n")) == ["terminator", "crlf"]
    assert _kinds(segment_line("..dotted\r\n")) == ["stuffing", "text", "crlf"]


def test_bare_lf_is_not_a_crlf_segment():
    assert "crlf" not in _kinds(segment_line("text\n"))


def test_short_tabbed_line_is_malformed_not_guessed():
    assert _kinds(segment_line("1only\ttwo\r\n")) == ["malformed", "crlf"]


def test_request_segments():
    assert _kinds(segment_request("\r\n")) == ["selector", "crlf"]
    assert segment_request("\r\n")[0].text == ""
    assert _kinds(segment_request("/search\tghost\r\n")) == ["selector", "tab", "query", "crlf"]


def test_split_lines_keeps_crlf_and_unterminated_tail():
    assert split_lines("a\r\nb\r\n") == ["a\r\n", "b\r\n"]
    assert split_lines("a\r\nb") == ["a\r\n", "b"]
    assert split_lines("") == []
    assert len(segment_response("a\r\nb\r\n")) == 2


def _client() -> TestClient:
    return TestClient(create_app())


def _root_fixture(client: TestClient) -> dict:
    return client.post(
        "/api/replay", json={"host": "gopher", "port": 70, "selector": ""}
    ).json()


def test_replay_steps_carry_segments_that_match_their_raw_bytes():
    data = _root_fixture(_client())
    for step in data["steps"]:
        if step["direction"] in ("client", "server"):
            assert "".join(s["text"] for s in step["segments"]) == step["raw"]
            assert sum(s["bytes"] for s in step["segments"]) == step["bytes"]


def _analyze(client: TestClient, response: str):
    return client.post(
        "/api/analyze",
        json={"host": "gopher", "port": 70, "selector": "", "response": response},
    )


def test_analyze_unedited_response_introduces_nothing():
    client = _client()
    original = _root_fixture(client)["response"]
    body = _analyze(client, original).json()
    assert body["unchanged"] is True
    assert body["introduced_issues"] == []


def test_analyze_reports_a_missing_terminator():
    client = _client()
    broken = "iHello\t\terror.host\t1\r\n"
    body = _analyze(client, broken).json()
    assert body["unchanged"] is False
    assert body["summary"]["terminated"] is False
    assert any("period" in issue for issue in body["introduced_issues"])


def test_analyze_reports_a_deleted_tab():
    body = _analyze(_client(), "1Broken\t/x\tgopher70\r\n.\r\n").json()
    assert body["summary"]["item_count"] == 0
    assert body["issues"]


def test_analyze_rejects_oversized_input_and_unknown_target():
    client = _client()
    assert _analyze(client, "x" * 16_001).status_code == 422
    missing = client.post(
        "/api/analyze",
        json={"host": "nowhere.invalid", "port": 70, "selector": "", "response": "."},
    )
    assert missing.status_code == 404


def test_dossier_markdown_is_deterministic_and_labelled():
    client = _client()
    params = {"host": "gopher", "port": 70, "selector": ""}
    first = client.get("/api/dossier", params=params)
    second = client.get("/api/dossier", params=params)
    assert first.status_code == 200
    assert first.text == second.text
    assert first.headers["content-disposition"].startswith("attachment; filename=")
    assert "Not a packet capture" in first.text
    assert "No server was contacted" in first.text
    assert "\\r\\n" in first.text


def test_dossier_json_matches_replay_fixture():
    client = _client()
    params = {"host": "gopher", "port": 70, "selector": "", "format": "json"}
    body = client.get("/api/dossier", params=params).json()
    assert body["fixture"]["source"] == "authored"
    assert body["fixture"]["provenance"]
    assert body["items"]


def test_dossier_validates_inputs_on_the_server():
    client = _client()
    base = {"host": "gopher", "port": 70}
    assert client.get("/api/dossier", params={**base, "format": "pdf"}).status_code == 422
    assert client.get("/api/dossier", params={**base, "selector": "a\tb"}).status_code == 422
    assert client.get("/api/dossier", params={**base, "port": 0}).status_code == 422
    assert client.get("/api/dossier", params={"host": "x.invalid", "port": 70}).status_code == 404
