---
inclusion: always
---

# Tech steering

## Stack (fixed unless the user approves a change)

| Layer | Choice |
| --- | --- |
| Language | Python 3.12+ (3.13 works; avoid 3.12-only syntax) |
| Backend | FastAPI + Uvicorn |
| DB | SQLite + SQLAlchemy 2.x ORM (no Alembic; create tables at startup) |
| Templates | Jinja2, server-rendered, progressive enhancement |
| Frontend JS | One small vanilla module. No bundler, no framework, no CDN dependency. |
| CLI | Typer + Rich, talks to the same HTTP API |
| Tests | pytest |
| Package manager | `uv` if available, otherwise `python -m venv` + `pip` |

## Hard constraints

1. **Fixtures only.** The transport layer resolves `(host, port, selector)` against recorded
   fixtures. No outbound sockets to third-party hosts, ever — not even behind a flag.
2. **Server-side truth.** Validation, ownership checks and status transitions happen in the API
   layer. The UI may mirror them for feedback but never replaces them.
3. **Deterministic demo.** Same fixture, same bytes, same transcript, every run. No randomness, no
   timestamps inside fixture payloads, no simulated latency that affects output.
4. **One command.** `./run.ps1` (Windows) or `./run.sh` (POSIX) starts the API and prints the URL.
5. **Explain, don't decorate.** Every UI affordance that touches protocol data must map to something
   real in the payload. No invented annotation.

## Code conventions

- `hotline/protocol/` is pure: no FastAPI, no database, no I/O beyond fixture loading. It must be
  importable and testable in isolation.
- Domain errors are explicit types (`ProtocolError` subclasses), not bare `HTTPException`.
- The API translates domain errors to HTTP once, in one place.
- Type hints everywhere. `from __future__ import annotations` at the top of modules.
- Fixture payloads are text-first JSON; raw bytes are preserved as escaped strings, not re-encoded.

## What "done" means

`pytest` green, `/health` 200, the seeded demo path works from a cold clone, and the README matches
what the code actually does.
