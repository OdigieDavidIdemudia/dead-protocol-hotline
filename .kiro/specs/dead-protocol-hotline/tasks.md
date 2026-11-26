# Tasks — Dead Protocol Hotline

## Phase 0 — Scaffold (this pass)

- [x] Steering: product, tech, structure
- [x] Spec: requirements, design, tasks
- [x] Hooks: test-on-edit, fixture-validate, stop-gate
- [x] Design tokens + variant decision recorded in `design/README.md`
- [x] Repo skeleton, `pyproject.toml`, run scripts, MIT license, `.gitignore`
- [x] `protocol/gopher.py`, `protocol/item_types.py` with unit tests
- [x] Fixture format + first authored fixture + `ReplayTransport`
- [ ] Review gate: confirm payload shape and screen list before UI work (not done in the IDE)

## Phase 1 — Day 1: spec the protocol, fixture the exchange

- [x] Protocol notes (`docs/protocol-notes.md`) with the RFC 1436 subset we implement, byte layout
      diagram, and the item-type table rendered from `item_types.py`
- [x] Fixtures (seven authored; no malformed-line fixture yet): root menu, text file, search prompt, search result, info-heavy menu, and one of
      each error (timeout, refused, bad selector, malformed line)
- [x] `POST /api/items/{id}/run` fully wired through `services/hotlines.py`
- [x] `GET /health` reports fixture count and database reachability (`database: ok`)

## Phase 2 — Day 2: client and UI

- [x] `db.py`, `models.py`, `schemas.py`, `deps.py`, `errors.py`
- [x] `api/auth.py` demo token (signed cookie + bearer), `api/items.py` create, list, read, patch, run (no delete); audit in `services/audit.py`
- [ ] Jinja base layout with tokens, theme toggle, cobweb/bat decorations
- [ ] Landing, workspace, detail, settings screens with all four states
- [ ] `app.js`: run action, optimistic pending, error recovery, theme persistence

## Phase 2b - Explain-it features

- [x] `protocol/annotate.py`: field-level segments that cover each line exactly once (tests in `tests/test_annotate.py`)
- [x] Hover-to-decode: `/api/replay` steps carry `segments`; `static/decode.js` shows label, byte count and explanation on hover or focus
- [x] Break it: `POST /api/analyze` reports the issues an edited response introduces compared with the recording; workspace panel with an escaped-bytes editor
- [x] Dossier export: `GET /api/dossier` as Markdown or JSON, deterministic, provenance included
## Phase 2c - First-visit flow

- [x] `run.ps1` finds a real Python 3.12+ (skips the Store stub), rebuilds a `.venv` that does not run, and prints the story URL
- [x] Landing "Begin the story" -> `/intro` -> `/workspace`; persona saved in `localStorage` with a 24-hour expiry and an id check; welcome-back card, `?persona=`, `?reset` and a footer "Start over" link (`tests/test_flow.py`)
- [x] Persona stat as a real step counter: step limits replace the old 60s and 45s timers, so nothing depends on a clock (`mission.js`, `personas.py`)
- [x] Guided first run on `/old/catalogue.txt`, with a new authored `about` fixture as the hint's destination (`tests/test_flow.py`)
- [x] Narrator reads three mission lines through browser speech when the narrator is on
- [x] Captions and sound cues: handshake after the dial, win and drop cues for the mission, captions for narration and sound (`captions.js`, `sound.js`)
- [x] Persona voices checked in `scripts/narrate.py`: four different stock neural voices with their own rate and pitch (read from the config; not listened to in this session)
- [x] Animated switchboard in the workspace (`board.js`): lamps from the fixture target list, packets from transcript steps, colours from recorded outcomes (`tests/test_flow.py`)

- [ ] Review gate: confirm in the IDE that the three features match requirements before extending them
- [ ] Remaining ideas, not started: type-character legend, Gopher vs HTTP side-by-side, permalinks per session (needs persistence)

## Phase 3 — Day 3: CLI, tests, submission

- [x] `hotline/cli.py` (typer + rich): `fixtures`, `types`, `run` (calls `/api/replay`)
- [x] `hotline/cli.py`: `sessions`, `show`
- [x] `tests/test_items.py` covering auth, ownership, run persistence, audit
- [x] `docs/demo-script.md` drafted for 2:50; timings are not yet rehearsed against a stopwatch
- [x] README: setup, demo path, Kiro evidence, limitations, license
- [ ] Optional: public deploy; otherwise document local demo as the deliverable

## Definition of done

- [ ] `pytest` green from a cold clone
- [ ] One command starts the app; `/health` shows fixtures loaded
- [ ] Demo path completes in under three minutes without narration from us
- [x] No outbound network calls from the protocol and services layers (checked by grep; the CLI calls only the local API)
