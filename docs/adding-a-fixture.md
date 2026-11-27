# Adding a fixture

The fixture pack is the durable part of this project. The app is a reader; the fixtures are the
library. This page is the whole contract for adding a target, so the project can keep growing after
the hackathon.

## The rule

Every exchange must be **authored or captured**, and it must say which. No fixture may claim to be a
packet capture when it was written by hand. The loader rejects a file without `source` and
`provenance`, and the tests reject dishonest provenance.

- `"source": "authored"` — written from RFC 1436 or a documented shape. Say what it was written from.
- `"source": "captured"` — recorded from a real server. Name the host and the date, and have
  permission to publish it.

## The file

One JSON file in [`fixtures/gopher/`](../fixtures/gopher/). The filename is not the key; the
`host`, `port` and `selector` are.

```json
{
  "id": "hello",
  "label": "Hello, world (a text file)",
  "source": "authored",
  "provenance": "Authored for the fixture pack from RFC 1436 section 3. Not a packet capture.",
  "host": "gopher",
  "port": 70,
  "selector": "/hello.txt",
  "outcome": "ok",
  "response": "Hello from a dead protocol.\r\n.\r\n",
  "steps": [
    {
      "direction": "client",
      "raw": "/hello.txt\r\n",
      "note": "The selector, then CRLF. That is the whole request."
    },
    {
      "direction": "server",
      "raw": "Hello from a dead protocol.\r\n",
      "note": "A type 0 item is plain text. The client renders the bytes until the period line."
    },
    {
      "direction": "server",
      "raw": ".\r\n",
      "note": "A line containing only a period ends the item, not the connection."
    }
  ]
}
```

### Fields

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | yes | Stable id used by the API and tests |
| `label` | yes | Human label for the target list |
| `source` | yes | `authored` or `captured` |
| `provenance` | yes | One or two sentences: where the exchange came from, and whether it is a capture |
| `host` | yes | Lowercased on load. Use `gopher` for the demo pack, not a real public host |
| `port` | yes | Integer 1–65535. Gopher's registered port is 70 |
| `selector` | one of | Exact selector, including the leading slash; `""` is the root menu |
| `selector_prefix` | one of | For index/search servers: the selector prefix, e.g. `/search?` |
| `outcome` | yes | `ok`, `error`, `timeout`, or another value the UI can colour |
| `response` | yes | The full server bytes as the app should replay them, with `\r\n` line endings |
| `steps` | yes | The annotated exchange. Each step has `direction` (`client`, `server`, `transport`), `raw`, and a `note` |

Use exact matching unless you are modelling an index server. An exact target wins over a prefix; the
longest prefix wins among prefix fixtures. Duplicate exact targets are a load error.

## The wire rules to check

- The request is the selector followed by `\r\n`. No HTTP verbs, headers or host field.
- A menu line is `type` + `display` + `TAB` + `selector` + `TAB` + `host` + `TAB` + `port` + `\r\n`.
- A text item ends with a line containing only `.` and `\r\n`.
- A text line that starts with `.` is dot-stuffed on the wire (`..`). The parser unstuffs it and the
  annotator marks the extra dot.
- Type `3` is an error. Keep the display string human-readable; the client shows it.
- An empty selector is the root menu, not an error.

## Test it

```bash
python -m pytest -q
```

Then run the app and dial it:

```bash
uvicorn hotline.main:app --reload --port 8000
```

- Browser: `/workspace`, then **Dial another target**.
- API: `POST /api/replay` with `{"host": "gopher", "port": 70, "selector": "/hello.txt"}`.
- CLI: `hotline run gopher /hello.txt` against a running app.
- Dossier: `GET /api/dossier?host=gopher&port=70&selector=/hello.txt&format=markdown`.

The `/health` fixture count and the switchboard update automatically. The count test is a minimum,
not an exact number, so a new fixture does not break it.

## Add it to a mission (optional)

Missions are data in [`hotline/personas.py`](../hotline/personas.py). A mission step names a
`host`, `port`, `selector`, a prompt and a win condition. Use the new target there if it belongs in a
guided run; otherwise it is still available in free exploration and the switchboard.

## Keep it honest

- Do not put a live host in `host` unless the exchange is a real, permitted capture. The demo pack
  uses `gopher` so nothing can accidentally resolve to the public internet.
- Do not add socket code to `hotline/protocol/` or `hotline/services/`. A test scans those layers and
  fails the build if network imports appear. The replay transport is the only way to a server.
- Do not edit a fixture to make a test pass. Fix the parser or the fixture, then re-run the verifier.
- If you capture real traffic, keep the permission, the host and the date in `provenance`.

## After the hackathon

The fixture format is the reusable artifact:

- Build a teaching pack for a protocol course: one small, correct exchange per concept.
- Capture a real Gopher server with permission and keep the capture beside the authored fixtures.
- Fork the pack into another dead protocol (Finger, WAIS, early HTTP/0.9) by keeping the same
  `steps`/`provenance` shape and swapping the codec.
- Add a fixture viewer or a static site generated from the dossiers; the Markdown export is already
  deterministic.

The goal is that the explanations outlive this demo, not just this repository.
