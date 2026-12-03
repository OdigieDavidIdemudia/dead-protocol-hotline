# Dead Protocol Hotline — Project Plan

> **Deadline:** Friday, December 4, 2026, 2:00 PM PT
> **Category:** Resurrection
> **Status:** Live app, public repo and a 1:19 judge cut are in place. The free-tier Suno tracks were
> removed; the app uses the synthesized score. The Kiro verifier transcript is captured. The
> remaining work is the Kiro IDE screenshots, the YouTube upload and the Devpost submission.
> **Live app:** https://dead-protocol-hotline.vercel.app

This document follows the **actual** Kiroween 2026 rules, not the earlier three-day plan.
Source: https://kiroween.devpost.com/rules (read 2026-11-19).

---

## 1. What we are building

An app that revives **Gopher (RFC 1436)** and explains every byte of the exchange.

Press Run, and the app replays an authored Gopher fixture. A bat flies the request to a ghost, the
raw bytes stamp into the transcript, and each line gets a plain-English note: what the type
character means, why the terminator is a period, what a modern client would have done.

The explanation is the product. The page of Gopher is a side effect.

---

## 2. The rules that actually apply

| Item | Reality |
| --- | --- |
| Submission period | Oct 30 → **Dec 4, 2026, 2:00 PM PT** |
| Judging | Dec 16, 2026 → Jan 29, 2027 |
| Winners | on or around Feb 3, 2027 |
| Teams | up to 3 people |
| New projects only | Built during the submission period. Ours started Nov 17 — eligible |
| Kiro credits | 4,000 available, request by **Dec 1, 12:00 PM PT**, redeem by Dec 4 |

**Judging criteria — five, equally weighted at 20% each**

1. Potential Impact
2. Technological Implementation (how well Kiro is used)
3. Design
4. Innovation / Idea
5. Presentation

**Prizes we can realistically target**

| Prize | Value | Notes |
| --- | --- | --- |
| Best Resurrection | $5,000 | Category fit is exact |
| 1st / 2nd / 3rd overall | $30k / $20k / $10k | Long shot, but category winners compete |
| Best Demo | $1,000 | Judged on the video, no extra entry |
| Bonus Blog | 2,000 credits, 100 winners | Best odds on the board |
| Social Blitz | 3-month Pro+, 5 winners | One post, hashtag first |

Student and Startup bonuses only if they apply to you. Kiro Crew is a separate app and repo — out of
scope.

---

## 3. Submission checklist

| Requirement | State |
| --- | --- |
| Public GitHub repo | **Live** — <https://github.com/OdigieDavidIdemudia/dead-protocol-hotline> |
| Open-source license visible in About | `LICENSE` (MIT); GitHub detects it now that the repo is pushed |
| `.kiro/` at repo root, not gitignored | Done — steering, spec, 3 hooks, 1 custom agent |
| Working public URL | **Live** — https://dead-protocol-hotline.vercel.app |
| App stays available until Jan 29, 2027 | Needs a check-in; free tiers may sleep |
| Demo video, public YouTube, under 3 min | Not recorded. A silent 16-second rehearsal of the full path exists locally |
| Text description | Draft in README |
| Kiro write-up | Draft in `KIRO_USAGE.md`; verifier transcript captured, IDE hook/MCP/screenshots pending. Capture sheet: `docs/evidence/CAPTURE.md` |
| Category selected | Resurrection |
| No copyrighted music | Satisfied: in-app cues and the per-operator score are synthesized; no music files ship. The short `hotline/static/audio/` MP3s are original TTS narration. The Suno tracks were removed because the account is on the free, non-commercial tier. See `docs/audio-licensing.md` |

---

## 4. Architecture

```
browser ──► Jinja screens ─┐
CLI (typer) ──► HTTP ───────┼──► FastAPI /api ──► services ──► protocol core (pure)
                            │                        │
                            │                        ├──► fixtures + ReplayTransport
                            │                        └──► SQLAlchemy / SQLite
                            └── shared demo session token
```

Rules that hold it together:

1. `hotline/protocol/` has no I/O, no framework, no database.
2. `hotline/services/fixtures.py` is the only transport. No sockets in the protocol or service
   layers; a test fails the build if network code appears there.
3. Validation, ownership and status changes happen server-side.
4. Replay is deterministic: same input, same bytes, same transcript.

### Wire model

```
request   : selector CRLF              ("" = root menu)
menu line : type + display TAB selector TAB host TAB port CRLF
terminator: a line containing only "." CRLF
```

Text transfers **double** lines that start with `.`; the client restores them. This is the
`dot-stuffed-text` fixture and the best "aha" in the demo.

Types `0–9`, `+`, `T`, `g`, `I` are RFC 1436. `i`, `h`, `s`, `;`, `d`, `P`, `X` are community
conventions. The UI tags each type **RFC** or **convention**.

---

## 5. Data model

```
User            id, email, display_name, created_at
HotlineSession  id, owner_id, title, status, payload JSON, created_at, updated_at
AuditEvent      id, actor_id, action, object_type, object_id, created_at
```

`status ∈ draft | ok | error`. `payload` holds target, fixture id, transcript steps
(direction/raw/bytes/note/**start/end offsets**), decoded items, summary and error.

Byte offsets are added in Phase 1 because the byte-highlight feature needs them.

---

## 6. API

| Method | Path | Notes |
| --- | --- | --- |
| GET | `/health` | status, mode, fixture count, db state |
| POST | `/api/auth/demo` | idempotent demo user, cookie + bearer |
| GET | `/api/items` | current user's sessions |
| POST | `/api/items` | `{title, host, port, selector}` |
| GET | `/api/items/{id}` | 404 when not owned |
| PATCH | `/api/items/{id}` | field allow-list |
| POST | `/api/items/{id}/run` | replay + persist + audit; 200 even on protocol error |

Paths stay `/api/items` — the brief names them, and a checklist may look for them. The UI says
"session".

---

## 7. Screens

| Route | Purpose |
| --- | --- |
| `/` | Problem, sample annotated line, "fixtures only" notice, Start demo |
| `/app` | Session list, new-session panel with fixture suggestions |
| `/app/items/:id` | Stage + Run + raw transcript + decoded table + notes + audit |
| `/settings` | Demo user, theme, sound, volume, reset |

Detail screen is the money shot: stage strip on top, transcript and decoded table side by side,
per-step notes and audit trail below. Byte highlight is click/focus (not hover) so it works on
touch, keyboard and video.

---

## 8. Animation and sound

Motion follows the run. One state machine drives visuals, sound, and `aria-live` narration.

| State | Motion | Sound |
| --- | --- | --- |
| idle | bat asleep, ghost dim, candle out | none |
| dialing | wire pulse, ghost wakes | dial tone |
| sending | bat flies with the scroll | wing flutter |
| waiting | ghost sways, 3 dots | low hum |
| receiving | packets return, lines stamp in | typewriter clicks |
| parsing | gopher pops out, menu rows land | pop + chime |
| done | candle lights, sign flips | 3-note chime |
| error | ghost → tombstone, cobweb creeps | flatline beep |

Guardrails: skip button, ~15ms/char reveal, no flashing, reduced-motion support, raw bytes never
covered, mute control in the header. The workspace adds a state-driven ghost guide: after 2.5s idle
it points at the next allowed action and hides on hover, focus or click. The type 3 error is written
as a polite dead server, and the transcript glitches for 180ms; reduced motion disables the glitch
and the pulse. The per-operator score is synthesized at runtime; the four Suno tracks were removed
from the submission because the account is on the free, non-commercial tier. Provenance and the
decision are in `docs/audio-licensing.md`.

Files: `animations.css`, `stage.js`, `sound.js`, `transcript.js`, `sprites.svg`,
`templates/partials/_stage.html`.

---

## 9. Design system

**8-bit cartoon on a neobrutalist skeleton.** Midnight violet, pumpkin accent, pixel sprites,
scanlines and a limited Halloween palette — but the structure stays neobrutalist: 4px ink borders,
`6px 6px 0` hard shadows, zero radius, 44px controls.

Space Grotesk is replaced by a pixel/monospace pairing (`Press Start 2P` when available, monospace
otherwise). All protocol text is monospace; labels are uppercase.

Rules: one accent, no blur, no radius, scanlines never reduce text contrast, sprites never replace a
label, max two motifs per screen.

Source of truth: `design/standard.json` + `design/README.md`; tokens in
`hotline/static/tokens.css`; layout and components in `hotline/static/app.css`.

---

## 10. Kiro usage plan

The rules require real Kiro use, and the write-up must cover specific surfaces. Plan against the
exact prompts Devpost asks about.

| Write-up topic | What we will actually do | Artifact |
| --- | --- | --- |
| IDE / CLI / Web / Crew | Primary build in the **IDE**. Use the **CLI** for headless test runs and a scripted fixture check. Note where they differ. Web/Crew only if genuinely used | notes in `KIRO_USAGE.md` |
| Spec-driven development | Implement Phases 1–3 from `.kiro/specs/dead-protocol-hotline/tasks.md`, one task at a time, with the Review flow on requirements/design | `.kiro/specs/...` |
| Steering | Three steering docs, including a `fileMatch` rule that fires only on Python files | `.kiro/steering/` |
| Agent hooks | Tests on Python save, fixture validation on fixture save, Stop gate that re-checks tests, network isolation and honesty | `.kiro/hooks/` (v1 schema) |
| Custom agents | `protocol-verifier`: read-only RFC checker with pre-approved test commands | `.kiro/agents/protocol-verifier.json` |
| Property-based testing | Hypothesis properties for the parser: encode/decode round-trip, offsets are contiguous, dot-stuffing inverts, no crash on arbitrary bytes. Use Kiro's **Correctness** feature on the parser requirements | `tests/properties/` |
| MCP | Connect a browser-automation MCP to drive the run flow in a real browser and capture evidence; use a docs MCP while wiring FastAPI/Jinja | `.kiro/settings/mcp.json` |
| Powers | Use a power during UI work if one fits; otherwise say so instead of claiming it | notes |

**Honesty rule:** `KIRO_USAGE.md` records what was actually used, with dates and specific prompts.
The repo currently holds artifacts authored before Kiro sessions began; that is disclosed, not
dressed up.

---

## 11. Timeline (today is Nov 19)

| Date | Work |
| --- | --- |
| **Nov 19 (done)** | Kiro hooks rewritten to v1, custom agent added, git repo initialised, Vercel deploy live |
| Nov 20–22 | Phase 1: models, item API, run, byte offsets, dot-stuffing fixture, Hypothesis properties |
| Nov 23–26 | Phase 2: four screens, stage, sound, transcript reveal, a11y |
| Nov 27–29 | Phase 3: CLI run flow, landing polish, settings, error recovery |
| Nov 30 | Rough demo video, README refresh, `KIRO_USAGE.md` draft |
| **Dec 1** | Kiro credits request deadline (12:00 PM PT); publish blog post; final deploy check |
| Dec 2 | Final video (< 3 min), social post with `#KiroweenHackathon26` |
| Dec 3 | Submission draft, backup video, repo public check |
| **Dec 4, by 11:00 AM PT** | Submit (3-hour buffer) |

---

## 12. Video plan

Product-first judge cut: **1:19**, 1920×1080, voiceover and burned-in captions, no music. The
shot-by-shot script is in [`docs/demo-script.md`](docs/demo-script.md).

1. 0:00 Landing: "Gopher was the web before the web."
2. 0:05 Workspace: "The job: recover a catalogue the archive retired in 1998."
3. 0:12 Dial `/old/catalogue.txt`: "A selector, then two bytes of CRLF."
4. 0:20 Type 3 error: "The server refuses politely, and leaves a path."
5. 0:28 Dial `/about`: "Follow the path. Two steps."
6. 0:34 Transcript: "Type 0 is text. A period line ends the item."
7. 0:43 Break it: delete one tab.
8. 0:48 Parser complaint: "Expected four TAB-separated fields. Found three."
9. 0:56 Dossier: bytes, field meanings, provenance.
10. 1:03 Kiro: spec, steering, hooks, verifier; final report clean.
11. 1:12 Close: "Every byte explained. Zero live connections."

---

## 13. Risks

| Risk | Mitigation |
| --- | --- |
| Serverless SQLite is ephemeral | Reseed on boot; users lose saved sessions, never the demo. Move to a persistent host if judges report issues |
| Free tier sleeps | Keep-alive ping; note the cold start in the submission instructions |
| Kiro evidence thin | Drive Phases 1–3 from Kiro, record prompts and screenshots, write `KIRO_USAGE.md` honestly |
| Scope creep | One protocol, one read-only flow. Effects follow the run, never replace it |
| Video over 3 minutes | The judge cut is 1:19; the script is 11 beats and the product is working by 0:12 |
| Credits run out | Request the 4,000 now, not Dec 1 |
| Public repo missing at the end | Push on day one, keep pushing |

---

## 14. Open decisions

- GitHub repo name and owner (public, personal account `OdigieDavidIdemudia`?).
- Whether to pursue Student / Startup / Ghost-of-2025 bonuses.
- Persistent host now (Railway/Render + disk) or after the first judge-facing test.
