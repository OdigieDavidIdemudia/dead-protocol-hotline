"""Property-based checks for the Gopher codec and the line annotator.

These are the properties the Kiro Correctness capture can run. They are deliberately small:
the parser is pure, so Hypothesis can explore a lot of wire shapes quickly.
"""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from hotline.protocol import (
    encode_text,
    parse_response,
    segment_line,
    stuff_line,
    unstuff_line,
)

ANY_TEXT = st.text(
    alphabet=st.characters(blacklist_categories=("Cs",)),
    max_size=200,
)
TEXT_LINE = st.text(
    alphabet=st.characters(
        blacklist_categories=("Cc", "Cs"),
        blacklist_characters="\t\r\n",
    ),
    max_size=60,
)
TERMINATED_LINE = TEXT_LINE.filter(lambda line: line != ".")


@settings(max_examples=100, deadline=None)
@given(ANY_TEXT)
def test_parse_response_never_raises(raw: str) -> None:
    parsed = parse_response(raw)
    assert parsed.byte_count == len(raw.encode("utf-8"))


@settings(max_examples=80, deadline=None)
@given(st.lists(TEXT_LINE, max_size=8))
def test_encode_text_round_trips_every_line(lines: list[str]) -> None:
    parsed = parse_response(encode_text(lines))
    assert parsed.terminated is True
    assert parsed.kind in {"text", "empty"}
    assert parsed.text_lines == lines


@settings(max_examples=100, deadline=None)
@given(TEXT_LINE)
def test_stuffing_round_trips(line: str) -> None:
    assert unstuff_line(stuff_line(line)) == line


@settings(max_examples=50, deadline=None)
@given(st.lists(TERMINATED_LINE, min_size=1, max_size=5))
def test_a_period_line_terminates_text(lines: list[str]) -> None:
    wire = "".join(line + "\r\n" for line in lines) + ".\r\n"
    parsed = parse_response(wire)
    assert parsed.terminated is True
    assert parsed.text_lines == lines


@settings(max_examples=100, deadline=None)
@given(ANY_TEXT)
def test_segment_line_covers_the_line_exactly_once(raw: str) -> None:
    segments = segment_line(raw)
    assert "".join(segment.text for segment in segments) == raw
    if not segments:
        return
    assert segments[0].start == 0
    for left, right in zip(segments, segments[1:]):
        assert left.end == right.start
    assert segments[-1].end == len(raw)
