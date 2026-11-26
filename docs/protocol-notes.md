# Protocol notes: Gopher (RFC 1436) as implemented

These notes describe what `hotline/protocol/gopher.py` and `item_types.py` do today. They are a
read-only subset of RFC 1436. Nothing here opens a socket; the bytes come from fixtures in
`fixtures/gopher/`, which are authored, not packet captures.

## Request

`selector CRLF`. An empty selector (just CRLF) asks for the root menu.

- `encode_request(selector, query=None)` returns the exact bytes. A search query is appended as
  `selector TAB query CRLF`.
- `validate_selector` raises `BadSelector` (code `bad_selector`) for CR, LF or TAB in the selector,
  or more than 255 UTF-8 bytes. A query containing CR, LF or TAB is also refused, so a value cannot
  smuggle a second request.

## Response framing

- Lines end with CRLF. Only CRLF splits lines.
- An item ends with a line that is exactly `.` (then CRLF). A line such as ` .` or `.  ` is
  ordinary text. The period line ends the item, not the connection.
- A period line before the last line is reported in `issues`. A missing terminator is reported in
  `issues`, because a client cannot tell a short item from a truncated one.
- A bare LF or CR inside a line is not a line break. It is counted in one `issues` entry and left
  in the line. A final line without CRLF is also reported.

## Dot-stuffing

In text transfers a line that begins with `.` is sent with one extra `.`, so a text line that is
only `.` cannot end the item.

- `stuff_line(".")` returns `..`; `stuff_line(".x")` returns `..x`.
- `unstuff_line` removes one leading `.` from a line that starts with `..`.
- `encode_text(lines)` stuffs each line, adds CRLF and appends the terminator.
- `parse_response` unstuffs every non-menu line. Menu lines start with a type character and contain
  TABs, so they are not stuffed.
- Fixture `dot-stuffing` shows this on the wire.

## Menu lines

`type+display TAB selector TAB host TAB port CRLF`, four fields.

- The first character of field one is the item type; the rest is the display string.
- Fewer than four fields: the line is not an item and an `issues` entry says how many were found.
- More than four fields: the trailing three are selector, host and port, the rest is display text,
  and an `issues` entry says so.
- A port that is not a number, or outside 1-65535, is kept as `None` and flagged.
- Lines with no TAB inside a menu are shown as text and counted in an `issues` entry.

Known limit: a response does not carry the requested item type, so a **text** line that contains
three or more TABs and does not start with a period is ambiguous. This build parses it as a menu
line. No shipped fixture does that; a future parser that receives the item type can remove the
ambiguity.

## Item types

`item_types.py` holds two groups:

- **RFC 1436:** `0` text, `1` menu, `2` CSO, `3` error, `4` BinHex, `5` DOS archive,
  `6` uuencoded, `7` search index, `8` telnet, `9` binary, `+` mirror, `T` tn3270, `g` GIF,
  `I` image.
- **Community convention:** `i` info, `h` HTML, `s` sound, `;` video, `d` document, `P` PDF,
  `X` XML.

Each entry carries a `standard` field (`RFC 1436` or `convention`), a MIME mapping, a category and
a note. The UI labels each badge `RFC` or `conv`. An unknown type is shown as unknown and is not
followable. Type `i` lines are not followable and carry an empty selector with a placeholder host.

## Result shape

`parse_response` returns `ParsedResponse`: `kind` (`menu`, `text` or `empty`), `items`,
`text_lines` (unstuffed), `terminated`, `issues`, `byte_count`, `line_count`, and a `summary`.
Errors are `ProtocolError` subclasses (`BadSelector`, `MalformedResponse`); the API translates them.

## Fixture rules

Each fixture file declares `source` (`authored` or `captured`) and `provenance`. Every shipped
fixture is `authored` and says "Not a packet capture". Server steps must be byte-for-byte slices of
`response`, and every menu line must have four TAB-separated fields. `tests/test_replay.py`
checks this.
