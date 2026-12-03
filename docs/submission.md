# Devpost submission draft

> Paste each section into the matching Devpost field. Placeholders are in `[square brackets]`.
> Do not add a claim that is not in `KIRO_USAGE.md` or visible in the repository.

## Project name

**Dead Protocol Hotline**

## Tagline

A bridge that lets a modern interface talk to a dead protocol — and explains every byte before the
last client disappears.

## Category

**Resurrection**

## In 30 seconds

- **What:** a Gopher client that replays a dead server and explains every byte of the exchange — the
  request line, the type character, the TAB fields, the period terminator, and the provenance.
- **Who:** people learning protocols, maintainers of legacy systems, and anyone who wants to see how
  the early web actually worked.
- **Why:** the clients are disappearing, but the wire format and the explanations should not. Every
  run ends with a portable Markdown/JSON dossier, and the fixture format is documented so other
  people can add targets.
- **Try it:** <https://dead-protocol-hotline.vercel.app> — pick the Night Operator and dial twice.

## Inspiration

Protocols do not die when their servers stop. They die when the last client stops rendering the
answer. Gopher is the clearest example: the menu format is tiny, the old servers still exist in
archives, and almost nothing modern can read a type character and tell you what it means. I wanted
to build the client that outlives the client — one whose real product is the explanation.

## What it does

You dial a dead Gopher target. The hotline replays an authored exchange, then explains it: the
request line, the type character of every entry, the TAB fields, the period that ends the item, and
what a modern client would have done.

The guided run is a small mission per operator. The Night Operator dials `/old/catalogue.txt`, reads
the type 3 error, and follows the path it names (`/about`). The Archivist documents
`/how-gopher-works.txt` and must export the dossier. The Exorcist reads `/dot-stuffing.txt`. The
Speedrunner dials `/about` directly. The raw transcript and decoded menu sit above the switchboard.
Hover any piece of a line to see what those bytes are. Open **Break it** to delete a tab or the
closing period and watch the parser report exactly what the edit broke. Export the exchange as a
deterministic Markdown or JSON dossier with its provenance.

A small pixel ghost appears when the run pauses and points at the next allowed action — “The
switchboard is cold. Dial the catalogue.” — then gets out of the way. The type 3 error is written as
a polite dead server, not a stack trace: “The line is dead. It is also being polite.”

No live Gopher server is contacted. Every exchange comes from a fixture in `fixtures/gopher/`, and
every fixture says whether it is authored or captured.

## How I built it

- **Protocol core.** A pure Python codec for the read-only RFC 1436 subset: strict `CRLF` framing,
  the exact period terminator, dot-stuffing, menu parsing, per-line issues, and field-level
  annotation. No sockets, no framework, no database in `hotline/protocol/`.
- **Replay transport.** One loader and one `ReplayTransport` read the authored fixtures. A test
  scans the protocol and service layers and fails if network code appears there.
- **API and persistence.** FastAPI, Jinja screens, SQLite/SQLAlchemy, a seeded demo user, item
  CRUD/run, audit events and the annotated transcript. The same transcript builder feeds
  `/api/replay` and saved sessions. The public Vercel demo is stateless: the browser flow and
  read-only APIs need no auth; SQLite persistence and the demo login are part of the local run.
- **Two surfaces.** A browser workspace for the mission and transcript; a Typer/Rich CLI for
  `fixtures`, `types`, `run`, `sessions` and `show`.
- **Design.** An 8-bit Halloween skin on a neobrutalist skeleton: pixel sprites, scanlines, chunky
  ink borders, hard shadows, dark and light modes.
- **Mischief, then the next tap.** A pixel ghost appears after a pause and points at the only
  allowed next action; it hides on hover, focus or click. The type 3 error is a polite dead server,
  and the transcript glitches for 180ms before the hint appears. Reduced motion disables the glitch
  and the pulse.
- **Sound.** A per-operator score synthesized at runtime with the Web Audio API. No music files
  ship, so the project has no third-party music and no licensing tail. The short
  `hotline/static/audio/` MP3s are the project's own TTS narration.
- **Verification.** pytest, Hypothesis properties, fixture honesty tests, an AST no-network scan,
  and a read-only Kiro `protocol-verifier` agent whose clean transcript is committed.

## How Kiro was used

Kiro is the spec and verification surface.

| Kiro feature | Where | What it did |
| --- | --- | --- |
| **Spec** | `.kiro/specs/dead-protocol-hotline/` | EARS requirements, the wire/design document and the phased task list. The API, persistence layer and mission model came from here |
| **Steering** | `.kiro/steering/` | Product, technical and structure rules that constrain every change |
| **Hooks** | `.kiro/hooks/` | Tests on Python save, fixture validation on fixture save, and a Stop gate for tests, provenance and honesty |
| **Custom agent** | `.kiro/agents/protocol-verifier.json` | A read-only verifier with pre-approved test commands: wire rules, dot-stuffing, fixture provenance and the no-socket claim |
| **Kiro CLI** | `KIRO_USAGE.md` §10 | Three recorded sessions: a repository audit that added `hotline run`, the persistence/API slice from the design document, and the verifier loop |
| **Evidence** | `docs/evidence/02-verifier-agent.txt` | The exact transcript. The verifier found fixture-shape, terminator, port and annotation defects; I fixed them and re-ran until the report was clean |

The `.kiro/` directory is at the repository root and is not gitignored.

The IDE hook, MCP and Correctness captures are still being collected; `KIRO_USAGE.md` states which
surfaces were used and which were not.

## Challenges

- **Strict but readable.** A parser that is merely permissive cannot explain a protocol. I kept the
  framing exact and made every malformed shape an explicit issue instead of a silent recovery.
- **Dot-stuffing.** A text line that starts with `.` is doubled on the wire. Getting stuffing,
  unstuffing, terminators and menu detection to agree across the parser and the annotator took a
  verifier loop and several property tests.
- **Honest fixtures.** Every exchange is authored. The loader requires `source` and `provenance`,
  and the tests reject anything that calls an authored fixture a capture.
- **The demo path.** The first version put the switchboard above the transcript and made the generic
  Run button louder than the mission. I moved the transcript up, made **Dial the catalogue** the
  primary action, collapsed free exploration behind a disclosure, and fixed a race where a fast hint
  click could be dropped while the transcript was still revealing.
- **Audio licensing.** The first build used four Suno tracks. The account is on Suno's free,
  non-commercial tier, so the tracks were removed from the submission rather than risk the
  ownership clause. The app now uses its synthesized per-operator score; the archive is documented
  in `docs/audio-licensing.md`.

## Accomplishments

- A working deployed app that replays a real wire format and explains every field.
- 122 tests, including Hypothesis properties for arbitrary input, dot-stuffing, terminators and
  annotation offsets.
- A clean Kiro verifier report after fixing the defects it found.
- No network code in the protocol or service layers; the no-network claim is enforced by a test.
- A deterministic dossier with provenance, so the record can be checked later.
- A coherent visual and audio identity that does not replace the protocol explanation.

## What I learned

- The transcript is the product. The page of Gopher is the side effect.
- Determinism is a feature: the same fixture gives the same bytes and the same record.
- A verifier is more useful when it can say “not clean” and point at a line. The clean re-run is
  only meaningful because the first runs found something.
- Honesty is easier to defend than a polished claim. The fixtures say they are authored, and the
  Kiro ledger says what was and was not used.

## What's next

- A settings screen and a saved-session list in the web UI. The API and CLI already have sessions.
- Session permalink pages, so one exchange can be cited directly.
- A type-character legend and a Gopher-versus-HTTP side-by-side.
- More dead protocols behind the same annotated-transcript core: Finger, IRC, Usenet.
- Instrumental edits of the four themes for a quieter background bed.
- Keep the deployed app warm through the judging period.

## Built with

Python, FastAPI, Jinja2, SQLite, SQLAlchemy, Pydantic, Typer, Rich, httpx, pytest, Hypothesis,
HTML, CSS, JavaScript, **Kiro** (spec, steering, hooks, custom agent, Kiro CLI), Vercel.

## Try it out

- **Live app:** <https://dead-protocol-hotline.vercel.app>
- **Source:** <https://github.com/OdigieDavidIdemudia/dead-protocol-hotline>
- **Demo video:** `[YouTube URL]`
- **Kiro evidence:** <https://github.com/OdigieDavidIdemudia/dead-protocol-hotline/blob/main/KIRO_USAGE.md>
- **Verifier transcript:** <https://github.com/OdigieDavidIdemudia/dead-protocol-hotline/blob/main/docs/evidence/02-verifier-agent.txt>

## YouTube description (paste-ready)

**Title:** Dead Protocol Hotline — every byte of a dead protocol, explained (Kiroween 2026)

> Gopher was the web before the web. Its servers are still out there; its clients are gone. Dead
> Protocol Hotline replays an authored Gopher exchange and explains the request line, every type
> character, the TAB fields, the period terminator, and the fixture's provenance. A small ghost
> points at the next action; the dead server apologises when it refuses.
>
> Built for Kiroween 2026 (Resurrection). Kiro is the spec and verification surface: `.kiro` specs
> and steering, hooks wired to the tests and fixture checks, and a read-only `protocol-verifier`
> custom agent. The final verifier report is clean; 122 tests pass.
>
> Live: <https://dead-protocol-hotline.vercel.app>
> Source: <https://github.com/OdigieDavidIdemudia/dead-protocol-hotline>
> Kiro evidence: <https://github.com/OdigieDavidIdemudia/dead-protocol-hotline/blob/main/KIRO_USAGE.md>
> Verifier transcript: <https://github.com/OdigieDavidIdemudia/dead-protocol-hotline/blob/main/docs/evidence/02-verifier-agent.txt>
>
> Chapters
> 0:00 A dead protocol, still readable
> 0:05 The mission: recover the retired catalogue
> 0:12 The whole request: a selector and CRLF
> 0:20 Type 3: the server refuses and leaves a path
> 0:28 Follow the path: two steps
> 0:34 The transcript: type 0 and the period line
> 0:43 Break it: delete one tab
> 0:48 The parser says exactly what broke
> 0:56 The dossier: bytes, fields, provenance
> 1:03 Kiro on the record: spec, steering, hooks, verifier
> 1:12 Every byte explained
>
> No third-party music. The score is synthesized in the browser; the video is voiceover and
> captions.

**Tags:** Gopher, RFC 1436, protocol, retro web, Python, FastAPI, developer tools, Kiro, Kiroween

## Honesty notes

- Every shipped fixture is **authored**, not a packet capture. The fixture files say so, and the
  loader requires the provenance line.
- No live Gopher server is contacted. The protocol and service layers contain no network code; the
  CLI calls the app's own local API.
- No third-party music ships. The four Suno tracks were removed because the account is on Suno's
  free, non-commercial tier; the in-app score is synthesized and the demo video is voiceover and
  captions only. The archive and the decision are in `docs/audio-licensing.md`.
- Kiro claims are limited to what `KIRO_USAGE.md` records. The verifier transcript is real; the IDE
  hook and MCP screenshots are still pending.

## 30-second pitch

> Gopher was the web before the web. Its servers are still out there; its clients are gone. Dead
> Protocol Hotline replays an authored Gopher exchange and explains every byte: the type character,
> the TAB fields, the period that ends the item. A guided mission recovers a retired catalogue, a
> Break-it editor shows what one bad tab does, and a dossier records the exchange with provenance.
> No live server, no sockets in the protocol layer, no guessing. The transcript is the product.

## Before you publish

- [ ] Upload `dead-protocol-hotline-demo.mp4` (1:19, 9.5 MB, no music) to YouTube as **Public** and
      paste the URL into **Try it out** above.
- [ ] Use [`docs/assets/dead-protocol-hotline-thumbnail.png`](assets/dead-protocol-hotline-thumbnail.png)
      (1280×720) as the YouTube thumbnail. A copy is in `C:\Users\DELL\Downloads\dead-protocol-hotline-thumbnail.png`.
- [ ] Capture the four Kiro IDE screenshots in [`docs/evidence/CAPTURE.md`](evidence/CAPTURE.md);
      update `KIRO_USAGE.md` §10 and §11 with what was actually captured.
- [ ] Revoke the Vercel token used during setup, then create a new one only if another deploy is
      needed. It was pasted into a chat and must be treated as exposed.
- [x] **Done 2026-11-27:** deleted the eight old Vercel deployments that still served the removed
      Suno MP3s. Every checked deployment URL now returns 404; the production alias is clean.
- [x] **Done 2026-11-29:** live app re-checked. `/health` is `ok`, the ghost guide appears, the
      Night Operator mission recovers in two steps, and `/static/audio/music/operator.mp3` returns
      404.
- [ ] Submit before **December 4, 2026, 2:00 PM PT**.
