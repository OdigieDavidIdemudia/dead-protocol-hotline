"""The Gopher wire codec (RFC 1436, read-only subset).

Everything here is a pure function over text. No sockets, no database, no
framework imports. The point of the module is not to *fetch* a menu but to be
able to explain one, so every parsed value carries the reason it exists.

Request:  selector CRLF            (an empty selector asks for the root menu)
Response: menu lines, then ".\r\n" (the period line ends the item, not the connection)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from .item_types import ItemType, lookup

CRLF = "\r\n"
TERMINATOR = "."
MAX_SELECTOR_BYTES = 255


ResponseKind = Literal["menu", "text", "empty"]


class ProtocolError(Exception):
    """Base for failures that are the protocol's fault, not the HTTP layer's."""

    code = "protocol_error"
    field = ""

    def __init__(self, message: str, *, field: str = "") -> None:
        super().__init__(message)
        self.message = message
        if field:
            self.field = field

    def as_dict(self) -> dict[str, str]:
        payload = {"code": self.code, "message": self.message}
        if self.field:
            payload["field"] = self.field
        return payload


class BadSelector(ProtocolError):
    code = "bad_selector"


class MalformedResponse(ProtocolError):
    code = "malformed_response"


def validate_selector(selector: str) -> None:
    """Reject selectors that would change the shape of the request line."""
    if "\r" in selector or "\n" in selector:
        raise BadSelector(
            "A selector cannot contain CR or LF: that is the request terminator, "
            "and embedding it would send a second, unintended request.",
            field="selector",
        )
    if "\t" in selector:
        raise BadSelector(
            "A selector cannot contain a tab: Gopher reserves TAB for the search query.",
            field="selector",
        )
    encoded = selector.encode("utf-8")
    if len(encoded) > MAX_SELECTOR_BYTES:
        raise BadSelector(
            f"Selector is {len(encoded)} bytes; this bridge caps selectors at "
            f"{MAX_SELECTOR_BYTES} UTF-8 bytes.",
            field="selector",
        )


def encode_request(selector: str, query: str | None = None) -> bytes:
    """Build the exact bytes a Gopher client puts on the wire."""
    validate_selector(selector)
    if query is not None:
        if "\r" in query or "\n" in query or "\t" in query:
            raise BadSelector(
                "A search query is the last field on the line; it cannot contain "
                "CR, LF or TAB.",
                field="query",
            )
        selector = f"{selector}\t{query}"
    return (selector + CRLF).encode("utf-8")


@dataclass(frozen=True, slots=True)
class MenuItem:
    index: int
    type_char: str
    display: str
    selector: str
    host: str
    port: int | None
    type_name: str
    standard: str
    mime: str
    category: str
    followable: bool
    note: str
    raw: str
    issues: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, object]:
        return {
            "index": self.index,
            "type_char": self.type_char,
            "type_name": self.type_name,
            "standard": self.standard,
            "mime": self.mime,
            "category": self.category,
            "followable": self.followable,
            "display": self.display,
            "selector": self.selector,
            "host": self.host,
            "port": self.port,
            "note": self.note,
            "raw": self.raw,
            "issues": list(self.issues),
        }


@dataclass
class ParsedResponse:
    kind: ResponseKind
    items: list[MenuItem] = field(default_factory=list)
    text_lines: list[str] = field(default_factory=list)
    terminated: bool = False
    issues: list[str] = field(default_factory=list)
    byte_count: int = 0
    line_count: int = 0

    @property
    def summary(self) -> dict[str, object]:
        categories: dict[str, int] = {}
        for item in self.items:
            categories[item.category] = categories.get(item.category, 0) + 1
        return {
            "kind": self.kind,
            "item_count": len(self.items),
            "text_line_count": len(self.text_lines),
            "followable_count": sum(1 for item in self.items if item.followable),
            "categories": categories,
            "terminated": self.terminated,
            "byte_count": self.byte_count,
            "line_count": self.line_count,
            "issue_count": len(self.issues),
        }

    def as_dict(self) -> dict[str, object]:
        return {
            "kind": self.kind,
            "summary": self.summary,
            "items": [item.as_dict() for item in self.items],
            "text_lines": list(self.text_lines),
            "terminated": self.terminated,
            "issues": list(self.issues),
        }


def _note_for(item_type: ItemType, *, has_selector: bool) -> str:
    if item_type.category == "info":
        return (
            "An info line: text the server writes into its own menu. "
            "There is nothing to follow — it only makes the menu readable."
        )
    if item_type.category == "search":
        return (
            f"{item_type.note} The selector is the index; the client sends "
            "the terms after a TAB on the same line."
        )
    if not has_selector:
        return f"{item_type.note} No selector was given, so this entry cannot be followed."
    return item_type.note


def parse_menu_line(line: str, index: int) -> tuple[MenuItem | None, list[str]]:
    """Parse one menu line. Returns the item (or None) and any structural issues."""
    issues: list[str] = []
    if "\t" not in line:
        return None, ["Line has no TAB separators, so it is not a menu entry."]

    parts = line.split("\t")
    if len(parts) < 4:
        issues.append(
            f"Expected 4 TAB-separated fields (type+display, selector, host, port); "
            f"found {len(parts)}."
        )
        return None, issues
    if len(parts) > 4:
        issues.append(
            "Line has more than 4 fields. Tabs inside the display string are "
            "legal in practice; the trailing three fields are treated as "
            "selector, host and port."
        )

    head = parts[0]
    type_char = head[:1] if head else "?"
    display_parts = [head[1:], *parts[1:-3]]
    display = "\t".join(display_parts)
    selector, host, raw_port = parts[-3], parts[-2], parts[-1]

    port: int | None = None
    if raw_port.isascii() and raw_port.isdigit():
        candidate = int(raw_port)
        if 1 <= candidate <= 65535:
            port = candidate
        else:
            issues.append(f"Port {candidate} is outside the valid range 1-65535.")
    elif raw_port:
        issues.append(f"Port {raw_port!r} is not a number.")
    else:
        issues.append("Port is empty.")

    item_type = lookup(type_char)
    note = _note_for(item_type, has_selector=bool(selector))

    return (
        MenuItem(
            index=index,
            type_char=type_char,
            display=display,
            selector=selector,
            host=host,
            port=port,
            type_name=item_type.name,
            standard=item_type.standard,
            mime=item_type.mime,
            category=item_type.category,
            followable=item_type.followable,
            note=note,
            raw=line,
            issues=tuple(issues),
        ),
        issues,
    )


def stuff_line(line: str) -> str:
    """Dot-stuff one text line for the wire: a leading period is doubled.

    Without this, a text line that is just "." would end the item early.
    """
    return "." + line if line.startswith(".") else line


def unstuff_line(line: str) -> str:
    """Undo dot-stuffing on one received text line (".." at the start becomes ".")."""
    return line[1:] if line.startswith("..") else line


def encode_text(lines: list[str]) -> str:
    """Build a text-file response: stuffed lines, each ending CRLF, then the terminator."""
    return "".join(stuff_line(line) + CRLF for line in lines) + TERMINATOR + CRLF


def parse_response(raw: str) -> ParsedResponse:
    """Parse a complete Gopher response body (menu or text).

    Strict framing: lines end with CRLF, and only a line that is exactly "."
    ends the item. A bare LF or CR is not a line break; it is reported in
    ``issues`` and left inside the line it appeared in. In text lines, a
    leading ".." is restored to "." (dot-stuffing).
    """
    result = ParsedResponse(kind="empty", byte_count=len(raw.encode("utf-8")))

    lines = raw.split(CRLF)
    ends_with_crlf = raw.endswith(CRLF)
    if lines and lines[-1] == "":
        lines.pop()
    elif lines:
        result.issues.append(
            "The last line does not end with CRLF. Gopher lines are CRLF-terminated."
        )

    bare = sum(line.count("\n") + line.count("\r") for line in lines)
    if bare:
        result.issues.append(
            f"{bare} bare CR or LF character(s) found. Only CRLF ends a line, "
            "so they were not treated as line breaks."
        )

    if ends_with_crlf and lines and lines[-1] == TERMINATOR:
        result.terminated = True
        lines.pop()
    elif lines:
        result.issues.append(
            "The response ended without a line containing only a period. "
            "The client cannot tell a short item from a truncated one."
        )

    for trailing in lines:
        if trailing == TERMINATOR:
            result.issues.append("A period terminator appeared before the end of the response.")
            break

    result.line_count = len(lines)

    menu_items: list[MenuItem] = []
    text_lines: list[str] = []
    for index, line in enumerate(lines, start=1):
        # A leading period belongs to dot-stuffed text, not to a menu type. If a text
        # line contains tabs, parsing it as a menu would both invent an item and skip
        # the unstuffing step.
        if "\t" in line and not line.startswith("."):
            item, issues = parse_menu_line(line, index)
            if item is not None:
                menu_items.append(item)
                result.issues.extend(issues)
                continue
            result.issues.extend(issues)
        text_lines.append(unstuff_line(line))

    if menu_items:
        result.kind = "menu"
        result.items = menu_items
        if text_lines:
            result.issues.append(
                f"{len(text_lines)} line(s) carried no TAB separators and are shown "
                "as text inside the menu."
            )
    elif text_lines:
        result.kind = "text"
    result.text_lines = text_lines
    return result

def explain_request(selector: str, query: str | None = None) -> str:
    """Plain-English description of the request line, for the transcript."""
    if selector == "":
        base = (
            "An empty selector. The client sends nothing but CRLF, which every "
            "Gopher server interprets as 'give me your root menu'."
        )
    else:
        base = (
            f"The client sends the selector {selector!r} followed by CRLF. "
            "The selector is a path the server understands, not a URL."
        )
    if query is not None:
        base += (
            f" TAB then {query!r} follows on the same line: this is how a type 7 "
            "index receives its search terms."
        )
    return base


def describe_bytes(raw: str) -> str:
    """Byte-for-byte rendering used by the transcript panel when tabs must be visible."""
    return (
        raw.replace("\r\n", "\\r\\n\n")
        .replace("\t", "\\t")
        .replace("\r", "\\r")
    )
