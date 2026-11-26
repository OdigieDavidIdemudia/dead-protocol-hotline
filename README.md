# Dead Protocol Hotline

A bridge that lets a modern interface talk to a dead protocol before the last client disappears.
The MVP revives **Gopher (RFC 1436)** as a read-only hotline, and every exchange comes with an
annotated transcript that explains what each byte was doing.

> Status: a working public demo. The app replays authored fixtures, parses them with a pure
> RFC 1436 codec and returns an annotated transcript over `POST /api/replay`. Saved sessions, a demo user and an audit trail
> are stored in SQLite (`.hotline/hotline.db`); see
> [`.kiro/specs/dead-protocol-hotline/tasks.md`](.kiro/specs/dead-protocol-hotline/tasks.md) for the
> plan and [`PROJECT.md`](PROJECT.md) for rules, timeline and demo script. Wire rules as implemented:
> [`docs/protocol-notes.md`](docs/protocol-notes.md).
>
> Live at <https://dead-protocol-hotline.vercel.app>; `/health` reports `database: ok` and seven
> authored fixtures. Source: <https://github.com/OdigieDavidIdemudia/dead-protocol-hotline>.
## The problem

Protocols do not die when their servers stop. They die when their last client stops rendering the
answer. Gopher (1991) is a perfect example: the menu format is trivial, the servers still exist in
archives, and almost nothing modern can read a type character and tell you what it means.

## The idea

You dial a dead server. The hotline replays the exchange, then explains it: the request line, the
type character of every entry, the period line that ends the item, and why each one matters.
The transcript is the product. A page of Gopher is the side effect.

## What the code does

| Piece | What it does |
| --- | --- |
| `hotline/protocol/gopher.py` | Request encoding, strict CRLF response parsing, exact period-line terminator, dot-stuffing, menu parsing, per-line notes, a list of `issues` for anything malformed |
| `hotline/protocol/item_types.py` | RFC 1436 item table with MIME mapping and plain-English notes |
| `hotline/protocol/annotate.py` | Cuts a request or response line into contiguous field segments (type, display, selector, host, port, TAB, CRLF, terminator, dot-stuffing) with a label and explanation each |
| `hotline/services/dossier.py` | Builds the deterministic Markdown or JSON dossier of one fixture exchange |
| `hotline/services/fixtures.py` | Fixture loader and validation, replay transport, prefix matching for search |
| `fixtures/gopher/*.json` | Seven authored fixtures: root menu, text file, search, text with dot-stuffing, protocol error, a menu (`/about`) that the error points to, timeout |
| `GET /health` | Reports mode (`replay-only`) and loaded fixture count |
| `GET /` | Landing page that explains the root-menu fixture |
| `GET /workspace` | Run screen for picking a fixture target and playing the transcript |
| `static/persona.js` | Remembers the chosen persona in the browser (`localStorage`, 24-hour expiry, checked against the server-rendered persona list). Cosmetic only; the server never reads it. `/intro?reset=1` clears it and `/intro?persona=<id>` jumps into a scene |
| `static/mission.js` | The guided mission is data in `personas.py`. The Night Operator dials `/old/catalogue.txt`, reads the type 3 reply and follows the path it names; the Archivist documents `/how-gopher-works.txt` and must export the dossier; the Exorcist reads `/dot-stuffing.txt`; the Speedrunner dials `/about` directly. A step is one dial the server answered. Limits: Operator 6, Exorcist 4, Speedrunner 4; the Archivist has no limit but needs the dossier. No clocks |
| `static/captions.js` | Workspace captions: every narrated mission line, plus a plain description of each sound cue (for example "[low thud]"). Captions show even when the narrator is off, and describe the sound, not its meaning |
| `static/board.js` | The workspace switchboard: one lamp per fixture the server lists. A packet is one transcript step (amber out, purple back) and a lamp keeps the colour of its fixture's recorded outcome. It animates only from real steps and honours reduced motion |
| `GET /intro` | Cold open with four authored personas, each with a synthesized score, recorded narration and optional browser speech |
| Score | Synthesized per operator at runtime; no audio files or third-party music ship. The removed Suno tracks and their ids are archived in [`docs/audio-licensing.md`](docs/audio-licensing.md) |
| `POST /api/replay` | Takes `host`, `port`, `selector`; returns the fixture, a summary, annotated steps and parsed items. 422 for a bad selector, 404 with the target list when no fixture matches |
| `POST /api/analyze` | Takes a target plus an edited `response` (max 16,000 characters) and returns the parser's summary, issues, the issues the edit introduced compared with the recording, and per-line segments. The workspace "Break it" panel uses it. Nothing is fetched |
| `GET /api/dossier` | `host`, `port`, `selector`, `format=markdown\|json`. Downloads the annotated exchange with provenance. No timestamps, so the same fixture gives the same file |
| `POST /api/auth/demo` | Idempotent. Seeds the one demo user, returns a signed bearer token and sets an HttpOnly cookie |
| `/api/items` | `GET` lists, `POST` creates, `GET/PATCH /api/items/{id}` read and edit (title, host, port, selector only), `POST /api/items/{id}/run` replays the fixture, stores the transcript and audits it. Needs the demo token; another user's id returns 404. A recorded protocol failure is a 200 with `status: error` |
| `hotline` CLI | `hotline fixtures` and `hotline types` read the local catalogue. `hotline run [host] [selector]` calls `POST /api/replay` on a running hotline (start `./run.ps1` first) and prints each step. `hotline sessions` and `hotline show <id>` read saved sessions through the item API |
| `tests/` | `test_gopher.py` (wire rules), `test_replay.py` (fixture honesty, no-network AST scan), `test_api.py` (HTTP smoke), `test_annotate.py`, `test_items.py`, `test_themes.py`, `test_flow.py`, and `tests/properties/test_gopher_properties.py` (Hypothesis round-trips, arbitrary input and offsets). Run `python -m pytest -q` to see the current result |
## Quick start

One command, no paid service, no network access:

```powershell
./run.ps1          # Windows
```

```bash
./run.sh           # macOS / Linux
```

Then open <http://127.0.0.1:8000/health>.

Manual start, if you prefer:

```bash
python -m venv .venv
. .venv/bin/activate           # Windows: .\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
uvicorn hotline.main:app --reload --port 8000
python -m pytest -q
```

`uv` works too (`uv venv`, `uv pip install -e ".[dev]"`) if you have it; it is not required.

## Fixtures, and the honesty rule

Every exchange is **replayed from a file in `fixtures/gopher/`**. There is no socket code in the
protocol or service layers; a test fails the build if one appears there.

Each fixture states its `source` (`authored` or `captured`) and a `provenance` line. The fixtures
shipped today are **authored from RFC 1436 and the conventional shape of Gopher menus — they are not
packet captures**, and they say so. If we later record real traffic, it gets `"source": "captured"`
and a provenance that names the host and the date.

## Layout

```
.kiro/          steering, spec (requirements/design/tasks), hooks
design/         personal design standard copy + variant decision + token notes
fixtures/gopher authored fixtures (data, not code)
hotline/        app: protocol core, replay transport, FastAPI, CLI, templates, static
tests/          wire-rule tests, fixture honesty tests, API smoke tests, Hypothesis properties
```

## Design

8-bit cartoon on a neobrutalist skeleton: midnight-violet arcade palette, pixel sprites (bat, ghost,
gopher, tombstone), scanlines, chunky 4px ink borders, zero radius, hard 6px shadows. Dark by
default, light mode fully implemented. Tokens live in `hotline/static/tokens.css`, components in
`hotline/static/app.css`; the decisions and the mapping back to `design/standard.json` are in
[`design/README.md`](design/README.md).

## How Kiro is used

- `.kiro/steering/` — product, tech and structure steering that constrain every change.
- `.kiro/specs/dead-protocol-hotline/` — requirements in EARS form, a design document that fixes the
  wire model and the payload shape, and a phased task list.
- `.kiro/hooks/` — three hooks in Kiro's v1 schema: `PostFileSave` runs the suite on Python edits,
  `PostFileSave` validates fixtures when they change, and `Stop` injects an honesty/scope check.
- `.kiro/agents/protocol-verifier.json` — a read-only custom agent with pre-approved test commands
  that checks the wire rules, fixture provenance and the no-socket claim.

The verifier was run through the Kiro CLI. Its transcript is
[`docs/evidence/02-verifier-agent.txt`](docs/evidence/02-verifier-agent.txt); after the fixes in the
current tree, the final run reports clean. The remaining IDE captures are listed in
[`docs/evidence/CAPTURE.md`](docs/evidence/CAPTURE.md).

The artifacts above exist in this repository.
`KIRO_USAGE.md` is the evidence ledger: it records what was actually used, session by session, and
states plainly which parts of the build predate the first Kiro session.

## Roadmap

Not built yet: a settings screen, a session list in the web UI (the API and CLI have it), and session permalinks as pages. The timed demo script is in `docs/demo-script.md`. Detail is in
the spec task list.
## License

MIT covers the source code — see [`LICENSE`](LICENSE). No third-party music ships; the in-app score
is synthesized. The removed Suno tracks are documented in
[`docs/audio-licensing.md`](docs/audio-licensing.md).
