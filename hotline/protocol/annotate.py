"""Field-level annotation of Gopher lines (RFC 1436, read-only subset).

Pure functions over text. Each line is cut into contiguous segments that cover
every character of the line exactly once, so the UI can highlight a byte range
and the dossier can list it. Nothing here invents meaning: the explanation of a
segment comes from the RFC rule or from `item_types`.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from .item_types import lookup

CRLF = "\r\n"

SegmentKind = Literal[
    "type",
    "display",
    "selector",
    "host",
    "port",
    "tab",
    "crlf",
    "terminator",
    "text",
    "stuffing",
    "query",
    "malformed",
]


@dataclass(frozen=True, slots=True)
class Segment:
    kind: SegmentKind
    text: str
    start: int
    end: int
    label: str
    explain: str

    @property
    def byte_count(self) -> int:
        return len(self.text.encode("utf-8"))

    def as_dict(self) -> dict[str, object]:
        return {
            "kind": self.kind,
            "text": self.text,
            "start": self.start,
            "end": self.end,
            "bytes": self.byte_count,
            "label": self.label,
            "explain": self.explain,
        }


class _Builder:
    def __init__(self) -> None:
        self.segments: list[Segment] = []
        self.cursor = 0

    def add(self, kind: SegmentKind, text: str, label: str, explain: str) -> None:
        if text == "" and kind not in ("selector", "display"):
            return
        end = self.cursor + len(text)
        self.segments.append(Segment(kind, text, self.cursor, end, label, explain))
        self.cursor = end


_TAB_EXPLAIN = "TAB (0x09) separates the fields of a menu line. It is why a selector cannot hold a tab."
_CRLF_EXPLAIN = "CR LF (0x0D 0x0A) ends the line. RFC 1436 uses CRLF; a bare LF is not a line end."


def segment_request(raw: str) -> list[Segment]:
    """Segments of a client request line: selector, optional TAB + query, CRLF."""
    build = _Builder()
    body = raw[: -len(CRLF)] if raw.endswith(CRLF) else raw
    has_crlf = raw.endswith(CRLF)

    selector, tab, query = body.partition("\t")
    if selector == "":
        if not tab:
            build.add(
                "selector",
                "",
                "empty selector",
                "No selector bytes. Servers treat an empty selector as a request for the root menu.",
            )
    else:
        build.add(
            "selector",
            selector,
            "selector",
            "A string the server understands. It is opaque to the client and is not a URL.",
        )
    if tab:
        build.add("tab", tab, "TAB", "TAB after the selector introduces search terms (type 7 indexes).")
        build.add("query", query, "search terms", "The search terms. They run to the end of the line.")
    if has_crlf:
        build.add("crlf", CRLF, "CRLF", _CRLF_EXPLAIN)
    return build.segments


def segment_line(raw: str) -> list[Segment]:
    """Segments of one server line (menu entry, text line, or the terminator)."""
    has_crlf = raw.endswith(CRLF)
    body = raw[: -len(CRLF)] if has_crlf else raw
    build = _Builder()

    if body == ".":
        build.add(
            "terminator",
            ".",
            "terminator",
            "A line holding only a period ends the item. It ends the item, not the connection.",
        )
    elif body.startswith(".."):
        build.add(
            "stuffing",
            ".",
            "dot-stuffing",
            "A leading period in a text line is doubled on the wire. The receiver drops one.",
        )
        build.add("text", body[1:], "text", "A line of plain text. Gopher does not wrap or format it.")
    elif not body.startswith(".") and body.count("\t") >= 3:
        head, selector, host, port = body.rsplit("\t", 3)
        type_char, display = head[:1], head[1:]
        item_type = lookup(type_char)
        build.add(
            "type",
            type_char,
            f"type {type_char}: {item_type.name}",
            item_type.note or f"Item type {type_char}.",
        )
        build.add("display", display, "display string", "Text shown to the user for this entry.")
        build.add("tab", "\t", "TAB", _TAB_EXPLAIN)
        build.add("selector", selector, "selector", "What the client sends back to fetch this entry.")
        build.add("tab", "\t", "TAB", _TAB_EXPLAIN)
        build.add("host", host, "host", "The server that holds the entry. It may differ from the current one.")
        build.add("tab", "\t", "TAB", _TAB_EXPLAIN)
        build.add("port", port, "port", "TCP port of that server. 70 is the registered Gopher port.")
    elif not body.startswith(".") and "\t" in body:
        build.add(
            "malformed",
            body,
            "malformed entry",
            "A menu entry needs four TAB-separated fields. This line has fewer, so it is not parsed as one.",
        )
    else:
        build.add("text", body, "text", "A line of plain text. Gopher does not wrap or format it.")

    if has_crlf:
        build.add("crlf", CRLF, "CRLF", _CRLF_EXPLAIN)
    return build.segments


def split_lines(raw: str) -> list[str]:
    """Cut a response into lines, each keeping its CRLF. An unterminated tail is kept as-is."""
    parts = raw.split(CRLF)
    lines = [part + CRLF for part in parts[:-1]]
    if parts[-1] != "":
        lines.append(parts[-1])
    return lines


def segment_response(raw: str) -> list[list[Segment]]:
    return [segment_line(line) for line in split_lines(raw)]


def escape_wire(text: str) -> str:
    """ASCII-only rendering of the invisible bytes, for logs and the dossier."""
    return text.replace("\r", "\\r").replace("\n", "\\n").replace("\t", "\\t")
