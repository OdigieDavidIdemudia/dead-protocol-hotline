"""Unit tests for the Gopher codec.

These tests are the protocol's documentation: each one names a wire rule.
"""

from __future__ import annotations

import pytest

from hotline.protocol import (
    BadSelector,
    describe_bytes,
    encode_request,
    encode_text,
    explain_request,
    lookup,
    parse_menu_line,
    parse_response,
    stuff_line,
    unstuff_line,
)
from hotline.protocol.gopher import MAX_SELECTOR_BYTES


# ---------------------------------------------------------------- request side


def test_empty_selector_is_the_root_request():
    assert encode_request("") == b"\r\n"


def test_selector_is_sent_with_crlf():
    assert encode_request("/about") == b"/about\r\n"


def test_query_is_appended_after_a_tab():
    assert encode_request("/search", "ghosts") == b"/search\tghosts\r\n"


@pytest.mark.parametrize("bad", ["/a\r\n/b", "/a\nb", "/a\rb"])
def test_crlf_in_selector_is_refused(bad: str):
    with pytest.raises(BadSelector) as excinfo:
        encode_request(bad)
    assert excinfo.value.code == "bad_selector"
    assert excinfo.value.field == "selector"


def test_tab_in_selector_is_refused():
    with pytest.raises(BadSelector):
        encode_request("/a\tb")


def test_selector_length_is_checked_in_bytes():
    too_long = "/" + "a" * MAX_SELECTOR_BYTES
    with pytest.raises(BadSelector):
        encode_request(too_long)


def test_query_cannot_smuggle_a_second_request():
    with pytest.raises(BadSelector) as excinfo:
        encode_request("/search", "x\r\n/y")
    assert excinfo.value.field == "query"


def test_root_request_is_explained_in_plain_words():
    note = explain_request("")
    assert "root menu" in note


# --------------------------------------------------------------- response side


MENU = (
    "iReading room\t\terror.host\t1\r\n"
    "1About this archive\t/about\tgopher\t70\r\n"
    "0How Gopher works\t/how.txt\tgopher\t70\r\n"
    "7Search\t/search\tgopher\t70\r\n"
    "9Binary\t/blob.bin\tgopher\t70\r\n"
    ".\r\n"
)


def test_menu_lines_decode_into_typed_items():
    parsed = parse_response(MENU)
    assert parsed.kind == "menu"
    assert parsed.terminated is True
    assert len(parsed.items) == 5

    about = parsed.items[1]
    assert about.type_char == "1"
    assert about.display == "About this archive"
    assert about.selector == "/about"
    assert about.host == "gopher"
    assert about.port == 70
    assert about.category == "menu"
    assert about.followable is True


def test_info_line_is_not_followable():
    info = parse_response(MENU).items[0]
    assert info.category == "info"
    assert info.followable is False
    assert "nothing to follow" in info.note.lower()


def test_search_item_is_marked_as_a_query():
    search = parse_response(MENU).items[3]
    assert search.category == "search"
    assert "TAB" in search.note


def test_terminator_is_stripped_and_reported():
    parsed = parse_response(MENU)
    assert all("." != item.raw for item in parsed.items)
    assert parsed.summary["terminated"] is True


def test_missing_terminator_is_an_issue_not_a_crash():
    parsed = parse_response("0Only line\t/x\tgopher\t70\r\n")
    assert parsed.terminated is False
    assert any("without a line containing only a period" in issue for issue in parsed.issues)


def test_text_response_is_classified_as_text():
    parsed = parse_response("hello\r\nworld\r\n.\r\n")
    assert parsed.kind == "text"
    assert parsed.text_lines == ["hello", "world"]
    assert parsed.items == []


def test_empty_response_is_empty_and_unterminated():
    parsed = parse_response("")
    assert parsed.kind == "empty"
    assert parsed.terminated is False


def test_short_menu_line_reports_field_count():
    item, issues = parse_menu_line("0No host\t/x\r\n", 1)
    assert item is None
    assert any("found 2" in issue for issue in issues)


def test_invalid_port_is_kept_but_flagged():
    parsed = parse_response("0Bad port\t/x\tgopher\tnot-a-number\r\n.\r\n")
    item = parsed.items[0]
    assert item.port is None
    assert item.selector == "/x"
    assert any("not a number" in issue for issue in parsed.issues)


def test_non_ascii_superscript_port_is_flagged_not_a_crash():
    parsed = parse_response("1a\t/s\th\t\u00b2\r\n.\r\n")
    assert parsed.items[0].port is None
    assert any("not a number" in issue for issue in parsed.issues)


def test_empty_port_is_flagged():
    parsed = parse_response("1a\t/s\th\t\r\n.\r\n")
    assert parsed.items[0].port is None
    assert any("Port is empty" in issue for issue in parsed.issues)


def test_tabs_inside_display_text_are_preserved():
    line = "0Name\twith tab\t/x\tgopher\t70"
    item, issues = parse_menu_line(line, 1)
    assert item is not None
    assert item.display == "Name\twith tab"
    assert item.selector == "/x"
    assert any("more than 4 fields" in issue for issue in issues)


def test_unknown_type_is_shown_not_guessed():
    parsed = parse_response("ZFuture thing\t/z\tgopher\t70\r\n.\r\n")
    item = parsed.items[0]
    assert item.type_char == "Z"
    assert item.category == "binary"
    assert item.followable is False
    assert "not in RFC 1436" in item.note


def test_item_type_table_covers_the_rfc_core():
    for char in ("0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "+", "T", "g", "I", "i"):
        assert lookup(char).char == char


def test_describe_bytes_makes_separators_visible():
    rendered = describe_bytes("a\tb\r\n")
    assert "\\t" in rendered
    assert "\\r\\n" in rendered


def test_byte_count_matches_utf8_length():
    parsed = parse_response(MENU)
    assert parsed.summary["byte_count"] == len(MENU.encode("utf-8"))

# ------------------------------------------------- strict framing, dot-stuffing


def test_stuff_and_unstuff_round_trip():
    for line in ["plain", ".", "..", ".hidden", "...", " ."]:
        assert unstuff_line(stuff_line(line)) == line


def test_leading_period_is_doubled_on_emit():
    assert stuff_line(".") == ".."
    assert stuff_line(".hidden") == "..hidden"
    assert stuff_line("plain") == "plain"


def test_double_period_line_becomes_a_single_period():
    parsed = parse_response("before\r\n..\r\nafter\r\n.\r\n")
    assert parsed.terminated is True
    assert parsed.text_lines == ["before", ".", "after"]


def test_encode_text_stuffs_and_terminates():
    wire = encode_text(["a", ".", ".b"])
    assert wire == "a\r\n..\r\n..b\r\n.\r\n"
    assert parse_response(wire).text_lines == ["a", ".", ".b"]


def test_only_an_exact_period_line_terminates():
    parsed = parse_response("one\r\n .\r\n.  \r\n")
    assert parsed.terminated is False
    assert any("without a line containing only a period" in i for i in parsed.issues)
    assert parsed.text_lines == ["one", " .", ".  "]


def test_early_exact_terminator_is_reported():
    parsed = parse_response("one\r\n.\r\ntwo\r\n.\r\n")
    assert any("before the end" in issue for issue in parsed.issues)


def test_bare_lf_is_flagged_not_accepted_as_a_line_break():
    parsed = parse_response("one\ntwo\r\n.\r\n")
    assert parsed.terminated is True
    assert parsed.text_lines == ["one\ntwo"]
    assert any("bare CR or LF" in issue for issue in parsed.issues)


def test_missing_final_crlf_is_flagged():
    parsed = parse_response("one\r\n.")
    assert any("does not end with CRLF" in issue for issue in parsed.issues)


def test_period_without_crlf_is_not_a_valid_terminator():
    parsed = parse_response("one\r\n.")
    assert parsed.terminated is False
    assert any("without a line containing only a period" in issue for issue in parsed.issues)
