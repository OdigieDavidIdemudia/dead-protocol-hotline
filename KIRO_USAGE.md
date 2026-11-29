# How Kiro is used — evidence ledger

> Submission-facing record. Every claim points to a file, a command, a commit or a dated session.
> Last updated: 2026-11-25.

## The short version

Kiro is the **spec and verification surface** for this project. The requirements, design and task
list live in `.kiro/`; steering constrains the protocol layer; three hooks are configured; the
read-only `protocol-verifier` agent is defined; Playwright and Context7 MCP servers are configured.

The **Kiro CLI** ran three recorded sessions on 2026-11-24/25: a repository audit that added
`hotline run`, the persistence/API slice taken from `design.md` sections 4–5, and a
`protocol-verifier` loop that found wire/fixture defects, which were fixed and re-run to a **clean**
report.

The **Kiro IDE** is installed, but no IDE session has been recorded yet. That is why the hook,
custom-agent and MCP evidence below is marked **pending** rather than claimed. Where a surface was
not used, this file says so.

---

## 1. Disclosure

- **Phase 0 predates Kiro.** The protocol codec, replay transport, first fixtures, design tokens and
  first landing page were written before the first Kiro session, with another AI coding assistant
  driving the editor. The pre-cleanup history is not retained in the clean submission history.
- **The theme/audio/UI pass was not Kiro.** The persona modules, the removal of the standalone
  `/songs` page, the narration-aware music mix and the playback resume work were built in an
  OpenCode session (the pre-cleanup history). The Suno files were later removed from the submission
  because the account is on the free, non-commercial tier; the app uses the synthesized score. It is
  disclosed so this ledger is not read as a complete build history.
- The `.kiro/` artifacts were authored by hand in Kiro's formats.
- **Only the sessions in §10 are claimed as Kiro sessions.** Anything not listed there is not
  presented as Kiro work.
- **The verifier transcript is real.** `docs/evidence/02-verifier-agent.txt` is the output of
  `kiro-cli chat --v3 --agent protocol-verifier`. The final run reports clean after the fixes in
  the current tree. It is the one captured evidence file; the remaining screenshots are still
  pending.

---

## 2. Surfaces

| Surface | Used for | Status | Evidence |
| --- | --- | --- | --- |
| Kiro IDE | Spec review, hook capture, custom-agent runs, MCP evidence | **Installed; no recorded session yet** | `.kiro/` artifacts present; screenshots pending |
| Kiro CLI | Repo audit, `hotline run`, persistence/API slice, protocol-verifier loop | **Used — three recorded sessions on 2026-11-24/25** | §10; `hotline/cli.py`; `docs/evidence/02-verifier-agent.txt` |
| Kiro Web | Not used | — | — |
| Kiro Crew | Not used | — | — |

**Where the surfaces differ, honestly:** the CLI was the right tool for headless work — running
pytest, grepping the protocol and service layers, checking fixture provenance, and editing files in
one terminal. The IDE is where the spec Review flow, hook firing, custom agent and MCP need to be
observed, because those are panel-level events that a terminal cannot show. A fuller IDE-vs-CLI
comparison is an evidence task, not a claim we can make yet.

---

## 3. Spec-driven development

**Exists:**

- `.kiro/specs/dead-protocol-hotline/requirements.md` — R1–R10 in EARS form.
- `.kiro/specs/dead-protocol-hotline/design.md` — wire model, fixture schema, payload shape, API,
  error codes, UI, test matrix.
- `.kiro/specs/dead-protocol-hotline/tasks.md` — phased task list with checkboxes.

**What actually happened:**

- The persistence slice was implemented from `design.md` sections 4–5: SQLite models, demo auth,
  item CRUD/run, audit events, and `hotline sessions` / `hotline show` (current tree).
- The first Kiro CLI session audited the repo against the steering and spec, then added
  `hotline run` and its tests (also in the current tree).
- `tasks.md` was updated as work landed, including the `/api/items/{id}/run` checkbox.

**Not evidenced yet:** the Kiro **Review** flow on requirements/design, one-task-at-a-time commits,
and an example of Kiro pushing back on an underspecified task. Those are the next evidence items,
not things this file should imply happened.

---

## 4. Steering

**Exists:**

- `product.md` — audience, non-goals, and the "never imply a fixture is a live capture" rule.
- `tech.md` — fixtures only, server-side truth, determinism, code conventions.
- `structure.md` — loaded only for `**/*.py` via `inclusion: fileMatch`.

**Where the rules show up in the build:**

- `tech.md` forbids sockets and live traffic. `tests/test_replay.py` scans the protocol and service
  layers for network code, `services/fixtures.py` is the only transport, and `/api/replay` only reads
  authored fixtures. The live `/health` says `"mode": "replay-only"`.
- `product.md` requires honest provenance. Every fixture declares `"source": "authored"` and a
  provenance line saying it is not a packet capture; `docs/protocol-notes.md` repeats the rule.
- `structure.md` is a `fileMatch` rule for Python, which is why the steering has a narrower blast
  radius than an always-on document.

**Not evidenced yet:** a recorded moment where Kiro refused or corrected a change because of a
steering rule. The cleanest capture is to ask Kiro to add a socket path and record the refusal.

---

## 5. Hooks

**Exists** (Kiro v1 schema: `version`, `hooks[]`, PascalCase `trigger`, `matcher`, `action`):

| File | Trigger | Matcher | Action |
| --- | --- | --- | --- |
| `.kiro/hooks/test-on-python-edit.json` | `PostFileSave` | `\.py$` | `python -m pytest -q -x` |
| `.kiro/hooks/validate-fixtures.json` | `PostFileSave` | `fixtures.*\.json$` | `python -m pytest -q tests/test_replay.py` |
| `.kiro/hooks/stop-gate.json` | `Stop` | — | agent prompt: tests, network isolation, provenance, honesty |

**Status:** configured, **not observed firing** in the recorded CLI sessions, and no screenshot exists.
The session log says this plainly. Do not claim a hook caught a broken fixture until one does.

**Capture next:** open Kiro IDE, save a Python edit, and screenshot the `PostFileSave` pytest output
to `docs/evidence/01-hook-fired.png`. Then break a fixture and capture the validation hook.

---

## 6. Custom agents

**Exists:** `.kiro/agents/protocol-verifier.json` — read-only, `read` and `shell` only, shell limited
to `python -m pytest *` and `python -m hotline.cli *`, with resources pointing at the steering and
design docs.

**Status: invoked and captured.** On 2026-11-25 the agent ran several passes through
`kiro-cli chat --v3 --agent protocol-verifier`. It found:

- a type 3 fixture line without the four RFC fields;
- a test that only substring-matched server steps instead of checking ordered slices;
- a period without CRLF being accepted as a terminator;
- a Unicode superscript and an empty port crashing or escaping the issue list;
- `segment_line` disagreeing with `parse_response` on leading-dot lines with tabs;
- item types `i`, `h`, `d`, `P`, `X` presented as RFC 1436 rather than community conventions;
- no-socket copy that overstated what the AST scan covers.

Each was fixed in the current tree and the final run reports clean. The transcript is
`docs/evidence/02-verifier-agent.txt`; a screenshot is optional because the text is the exact output.

---

## 7. MCP

**Exists:** `.kiro/settings/mcp.json` with two local servers:

- `playwright` (`@playwright/mcp`) — drive the run flow in a real browser and capture screenshots.
- `context7` (`@upstash/context7-mcp`) — current FastAPI/Jinja documentation while wiring the API.

**Status:** configured, **not used in Kiro yet**.

**Capture next:** use Playwright MCP to open the app, follow the mission to `/about`, and save
`docs/evidence/03-playwright-run.png`. Use Context7 for one concrete FastAPI/Jinja question and note
the answer. The point is to show what MCP made possible that would otherwise have been manual.

---

## 8. Property-based testing and Correctness

**Status:** the Hypothesis properties are implemented in
`tests/properties/test_gopher_properties.py` and pass. Kiro **Correctness** has not been run yet.

The properties:

- `parse_response` never raises on arbitrary text and reports the byte count.
- `encode_text` → `parse_response` round-trips every text line, including dot-stuffed lines.
- `stuff_line` / `unstuff_line` invert each other.
- A real period line terminates a text item.
- `segment_line` covers the line exactly once, with contiguous offsets.

Hypothesis found one edge in the test expectation: an empty line list encodes to just `.\r\n`, so the
parsed kind is `empty`, not `text`. The round-trip still holds; the property now says so.

**Capture next:** run Kiro **Correctness** on the parser requirements and record whether it finds
anything Hypothesis did not. If it is not used, say that.

---

## 9. Powers

Not used. No power was applied to this build. Stating that is better than inventing a use; if a
power fits the remaining UI work, record which one and what it changed.

---

## 10. Session log

Only the rows below are claimed as Kiro sessions. Work outside them is disclosed in §1.

| Date | Surface | Task | What Kiro did | Artifact |
| --- | --- | --- | --- | --- |
| 2026-11-17 → 19 | none (pre-Kiro) | Phase 0 scaffold | Authored by hand / another assistant; disclosed above | pre-Kiro history (not retained) |
| 2026-11-24 | Kiro CLI | Repo audit, then add `hotline run` | Ran pytest; grepped `hotline/protocol` and `hotline/services` for socket and HTTP-client imports; checked all seven fixtures for `source: authored` and a "Not a packet capture" provenance line. Added `hotline run` (calls `POST /api/replay` through httpx) and tests, then ran it against a live uvicorn. Updated README, `tasks.md` and this file to match the code. No IDE hook observed, no sub-agent or MCP used, no screenshot. | `hotline/cli.py`, `tests/test_api.py` (current tree) |
| 2026-11-24 | Kiro CLI | Persistence/API slice from `design.md` §4–5 | Read the spec and structure steering; added `db.py`, `models.py`, `schemas.py`, `deps.py`, `errors.py`, `api/auth.py`, `api/items.py`, `services/hotlines.py`, `services/audit.py` and `services/transcript.py`; moved the replay transcript builder out of `main.py` so `/api/replay` and saved runs share it; added `hotline sessions` and `hotline show`. The full suite passes. A live uvicorn run through the CLI worked. No IDE hook, sub-agent, MCP or screenshot. | `hotline/api/`, `hotline/services/` (current tree) |
| 2026-11-25 | Kiro CLI | `protocol-verifier` loop | Ran the read-only verifier several passes. It found a type 3 fixture line without four fields, a substring-only step test, a period-without-CRLF terminator, empty/non-ASCII port handling, an annotate/parse disagreement, RFC-vs-convention type labels, and over-broad no-socket copy. Fixed each in the current tree; the final run reports **clean**. | `docs/evidence/02-verifier-agent.txt` (current tree) |
| 2026-11-24 → 25 | none (OpenCode, not Kiro) | Persona themes, `/songs` removal, smart narration mix | Built the theme strips in the persona modules, the workspace theme control, the gain/low-pass duck under narration, crossfades, fade in/out and playback resume. The Suno files were later removed from the submission on free-tier licensing grounds; the app uses the synthesized score. Disclosed; not claimed as Kiro work. | `hotline/personas.py`, `hotline/static/mission.js`; audio removed |
| 2026-11-29 | none (OpenCode, not Kiro) | Ghost guide, polite type 3 copy, one-frame glitch | Added the state-driven guide to the mission card (`mission.js`, `workspace.html`, `app.css`), the workspace error copy and the 180ms transcript glitch (`workspace.js`). 122 tests pass; deployed to Vercel and smoke-tested live. Disclosed; not claimed as Kiro work. | `hotline/static/mission.js`, `hotline/static/workspace.js`, `hotline/static/app.css` (current tree) |

The pre-cleanup history was discarded on 2026-11-26 when the repository was recreated with a clean
history; the first commit is the submission snapshot. The rows name the files each session produced;
`docs/audio-licensing.md` records the audio removal and the history reset.

### The CLI tasks, summarised

These are task summaries, not verbatim quotes:

1. **Audit and `hotline run`** — "Run the suite, grep the protocol and service layers for socket or
   HTTP-client imports, check every fixture's `source` and provenance, then add a `hotline run`
   command that calls `/api/replay` and test it against a live server."
2. **Persistence/API slice** — "Read `design.md` sections 4–5 and the structure steering. Add the
   SQLite models, demo auth, item CRUD/run and audit, move the transcript builder out of `main.py`,
   add `hotline sessions` and `hotline show`, and cover it with tests."
3. **Verifier loop** — "Run `protocol-verifier` against the tree, report every violation with file
   and line, fix what it finds, re-run until clean, and save the transcript."

---

## 11. Evidence index

The verifier transcript is captured. The remaining files are expected; nothing is claimed until it
exists. The step-by-step capture sheet is [`docs/evidence/CAPTURE.md`](evidence/CAPTURE.md).

| File | What it should show | Status |
| --- | --- | --- |
| `01-hook-fired.png` | `PostFileSave` pytest output in the Kiro IDE | Pending |
| `02-verifier-agent.txt` | `protocol-verifier` transcript; the final run reports clean | **Captured 2026-11-25** |
| `03-playwright-run.png` | Playwright MCP driving the mission to `/about` | Pending |
| `04-spec-review.png` | Review flow on requirements/design | Pending |
| `05-correctness.png` | Kiro Correctness result on the parser | Hypothesis suite in repo; Correctness capture pending |

---

## 12. The paragraph for the submission

> Kiro is the spec and verification surface for Dead Protocol Hotline. The requirements, design and
> task list live in `.kiro/`, steering keeps the protocol layer fixture-only and offline, and three
> hooks plus a read-only `protocol-verifier` agent are configured. The Kiro CLI ran three sessions:
> a repository audit that added `hotline run`, the persistence/API slice taken from the design
> document, and a verifier loop that found wire and fixture defects, which were fixed and re-run to a
> clean report. The IDE, hook and MCP evidence is still being captured; this ledger states which
> surfaces were used and which were not.

---

## 13. Capture order

1. **Hook** — open Kiro IDE, edit a Python file, screenshot `01-hook-fired.png`.
2. **Verifier agent — done.** Transcript at `docs/evidence/02-verifier-agent.txt`; final run clean.
3. **MCP** — drive the mission with Playwright MCP, screenshot `03-playwright-run.png`.
4. **Spec review** — open requirements/design in Review, record one change, `04-spec-review.png`.
5. **Correctness** — add the Hypothesis properties, run them, capture `05-correctness.png`.
6. **Update this file** with the dates, screenshots and any commit hashes added during the capture.

Until the hook, MCP, review and correctness files exist, the honest answer to "did Kiro do this?" is:
the three CLI sessions did, including a clean verifier loop; the IDE surface is configured and
pending.
