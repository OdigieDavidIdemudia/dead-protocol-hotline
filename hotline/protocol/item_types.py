"""Gopher item types: RFC 1436 plus the community conventions.

A Gopher menu is a list of typed links. The type character is the whole
contract between server and client: it tells the client what it will receive
if it follows the selector, and how to present it. Losing that table is
exactly how a protocol becomes unreadable, so it lives here as data — the UI
and the transcript annotations both read from this one source.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Category = Literal["menu", "text", "search", "binary", "info", "session", "error"]
Standard = Literal["RFC 1436", "convention", "unknown"]

_RFC_TYPES = frozenset("0123456789+TgI")
_CONVENTION_TYPES = frozenset("ihs;dPX")


@dataclass(frozen=True, slots=True)
class ItemType:
    char: str
    name: str
    mime: str
    category: Category
    followable: bool
    note: str

    @property
    def standard(self) -> Standard:
        if self.char in _RFC_TYPES:
            return "RFC 1436"
        if self.char in _CONVENTION_TYPES:
            return "convention"
        return "unknown"


_DEFINITIONS: tuple[ItemType, ...] = (
    ItemType(
        "0", "Text file", "text/plain", "text", True,
        "Send the selector, receive plain text ending with a line containing only a period.",
    ),
    ItemType(
        "1", "Menu", "application/gopher-menu", "menu", True,
        "The answer is another menu. Gopher is a tree of menus, not a graph of pages.",
    ),
    ItemType(
        "2", "CSO phone book", "application/gopher+-cso", "session", True,
        "A CSO/qi name server. Interactive and stateful; outside this read-only demo.",
    ),
    ItemType(
        "3", "Error", "text/plain", "error", False,
        "The server is reporting a failure. The body is human-readable text.",
    ),
    ItemType(
        "4", "BinHex archive", "application/mac-binhex40", "binary", True,
        "A Macintosh BinHex 4.0 archive. Binary payload in a 7-bit envelope.",
    ),
    ItemType(
        "5", "DOS archive", "application/zip", "binary", True,
        "A DOS binary archive, usually ZIP.",
    ),
    ItemType(
        "6", "uuencoded file", "application/octet-stream", "binary", True,
        "A uuencoded binary. Same era, same 7-bit transport trick as BinHex.",
    ),
    ItemType(
        "7", "Search server", "application/gopher-menu", "search", True,
        "An index. The selector is a query: the client appends TAB and the search terms.",
    ),
    ItemType(
        "8", "Telnet session", "application/x-telnet", "session", True,
        "Hands off to telnet. Gopher was often the directory that led to the terminal.",
    ),
    ItemType(
        "9", "Binary file", "application/octet-stream", "binary", True,
        "Raw bytes. The client must know to write a file instead of printing text.",
    ),
    ItemType(
        "+", "Redundant server", "application/gopher-menu", "menu", True,
        "A mirror. The client may retry here if the primary host is unavailable.",
    ),
    ItemType(
        "T", "TN3270 session", "application/x-tn3270", "session", True,
        "An IBM mainframe terminal session.",
    ),
    ItemType(
        "g", "GIF image", "image/gif", "binary", True,
        "An image. In 1991 the menu was the web page and the image was a separate fetch.",
    ),
    ItemType(
        "I", "Image", "image/*", "binary", True,
        "A generic image; the server does not say which format.",
    ),
    ItemType(
        "i", "Info line", "text/plain", "info", False,
        "Not a link. The server is writing text into its own menu: headings, warnings, blank lines.",
    ),
    ItemType(
        "h", "HTML", "text/html", "text", True,
        "Already a bridge to the web. Late Gopher servers offered HTML as one more type.",
    ),
    ItemType(
        "s", "Sound", "audio/*", "binary", True,
        "Audio. A later addition, not in the original RFC.",
    ),
    ItemType(
        ";", "Video", "video/*", "binary", True,
        "Video. Also a later addition.",
    ),
    ItemType(
        "d", "Document", "application/msword", "binary", True,
        "A word-processor document.",
    ),
    ItemType(
        "P", "PDF", "application/pdf", "binary", True,
        "A PDF, from the era when Gopher was already losing to the web.",
    ),
    ItemType(
        "X", "XML", "application/xml", "binary", True,
        "XML payload.",
    ),
)

ITEM_TYPES: dict[str, ItemType] = {item.char: item for item in _DEFINITIONS}

UNKNOWN_NOTE = (
    "The type character is not in RFC 1436. A modern client must not guess: "
    "show the raw field and let the reader decide."
)


def lookup(char: str) -> ItemType:
    """Return the item type for `char`, or a synthetic 'unknown' entry."""
    if not char:
        return ItemType("?", "Unknown", "application/octet-stream", "binary", False, UNKNOWN_NOTE)
    known = ITEM_TYPES.get(char)
    if known is not None:
        return known
    return ItemType(
        char, f"Unknown ({char!r})", "application/octet-stream", "binary", False, UNKNOWN_NOTE
    )


def is_known(char: str) -> bool:
    return char in ITEM_TYPES


def table() -> list[ItemType]:
    """All known types, in menu order, for docs and legend rendering."""
    return list(_DEFINITIONS)
