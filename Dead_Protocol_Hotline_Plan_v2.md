# Dead Protocol Hotline: Simple & Fun Plan

> **Status:** Phase 0 done (protocol core, fixtures, replay, tokens, Kiro artifacts, 40 tests).
> **Goal:** a spooky, delightful 3-minute demo that explains every byte of a dead protocol.
> **Rule:** keep it simple, keep it fun. If a task isn't in this file, it's optional.

---

## 1. The idea (one breath)

Gopher (RFC 1436) was the web before the web, and its clients died. This app is a client whose
only job is to **explain**: press Run, watch a bat fly the request to a ghost, see the raw bytes
stamp in, and read a plain-English note for every line.

The explanation is the product. The page of Gopher is a side effect.

---

## 2. Decisions (all kept)

Gopher, web UI + CLI on one API, authored fixtures only, neobrutalism, Halloween dark theme,
pumpkin `#FF7518` as the one accent, FastAPI + SQLite, CSS/Web Animations, Web Audio synthesis.
No live sockets, no paid services, no CDN.

New small decisions:
- **Sound:** on after the Start click; the ambient hum is a toggle in Settings (off by default).
- **Git:** commit as you go, one commit per task.
- **Deploy:** one small deploy early so there is a link. Fixtures + SQLite means nothing external.

---

## 3. Everything that makes it fun (all included)

**Characters**
- **Bat** (client): hangs asleep, flies across with the selector on a scroll
- **Ghost** (server): floats and sways, dims when idle
- **Gopher** (decoder): pops out of a hole with glasses when parsing a menu
- **Tombstone** (error): replaces the ghost
- **Candle**: unlit until a successful run, then flickers
- **Cobweb**: creeps across the transcript panel on error

**Sounds (all synthesized, no files):** dial tone, wing flutter, low hum while waiting, typewriter
clicks, pop + chime, 3-note success chime, flatline beep, and an optional ambient hum.

**Small "wow" extras**
- **Byte highlight:** hover a decoded row and its exact bytes light up in the transcript.
- **Visible control bytes:** show CR, LF and TAB as `␍ ␊ ⇥` so the hidden bytes are visible.
- **"What would HTTP do?"** a one-line modern comparison on some notes.
- **One broken fixture** (tombstone moment) that shows a problem flagged in plain English.

**Safe-and-friendly guardrails:** skip button on the transcript reveal, no flashing, reduced-motion
support, raw bytes never covered by an animation, sound off loses nothing.

---

## 4. Build order: nothing dropped, just ordered

Build in this order. Each step is a working demo, so if time runs short you only lose the last one.

| Step | What you build | Fun payoff |
| --- | --- | --- |
| **1. Make it run** | DB + models, create session, `POST /run`, transcript with byte offsets | You can run a session and get a full transcript |
| **2. The money screen** | Detail screen: raw transcript, decoded table, step notes, Run button, error state | The 3-minute story works |
| **3. First spooky pass** | Ghost bobbing, typewriter reveal (with skip), dial tone, chime, flatline, tombstone on error | It feels alive |
| **4. Full cast** | Bat flight with scroll, packets returning, gopher pop-up, candle lights, remaining sounds | The stage tells the story by itself |
| **5. The other screens** | Landing, session list, settings (theme, sound, volume, reset) | A complete app |
| **6. Finishing touches** | Cobweb creep, ambient hum toggle, byte highlight polish | Delight |
| **7. Ship it** | CLI `run`/`sessions`/`show`, demo script, README, deploy link, backup video | Submission |

Step 3 is the "cheap fallback" and step 4 is the upgrade. Steps 3-6 together are about 8-9 hours of
animation and sound work, and they are the heart of the project.

---

## 5. Keep these three safety nets (tiny but important)

1. **Fixtures keep their exact `\r\n` bytes.** Add a `.gitattributes` line (`fixtures/** -text`) so
   Windows git doesn't rewrite them and break byte counts.
2. **No network code in `protocol/` or `services/`.** Keep the existing test that fails the build if
   sockets or HTTP clients appear there. (The CLI is allowed to use HTTP.)
3. **Timeout recovery is honest.** Replaying the same fixture fails the same way, so the error screen
   offers "Try another target" and explains what a modern client does on a timeout.

---

## 6. Fixtures

You have five (root menu, text document, search results, error, timeout). Add only what's fun:
- `dot-stuffed-text`: why the terminator is a period (the best "aha" in the project)
- `malformed-menu`: the broken one, flagged in plain English

More fixtures only if there's time left over.

---

## 7. Protocol notes worth getting right (cheap, avoids easy corrections)

- Search (type `7`) sends `selector TAB query CRLF`.
- Text files end with a lone `.` line, and lines that begin with `.` are doubled.
- Many real servers just closed the connection instead of sending the terminator.
- Types `0-9`, `+`, `T`, `g`, `I` are in the RFC. `i`, `h`, `s` and later additions are community
  conventions. Show a small "RFC" or "convention" tag on each type.

---

## 8. Demo script (about 2:50)

1. **0:00** Landing: "Gopher was the web before the web. Its clients are gone." Fixtures only.
2. **0:15** Start demo, open the seeded root-menu session.
3. **0:30** Run. Bat flies, ghost answers, transcript stamps in.
4. **0:50** Point at a raw line: `␍␊`, tabs, the terminator.
5. **1:05** Hover a decoded row: the bytes light up. Explain types `1`, `0`, `7`, `i`.
6. **1:35** Read two notes. "This is the knowledge that died with the client."
7. **2:00** Run the timeout fixture: tombstone, cobweb, flatline, then "Try another target".
8. **2:25** CLI: `hotline fixtures`, then one run from the terminal.
9. **2:45** Close: "Every byte explained, zero live connections."

Silent path: the same script works with sound off.

---

## 9. If time runs short (cut in this order)

1. Ambient hum
2. Cobweb creep
3. Extra fixtures
4. "What would HTTP do?" lines
5. Light-theme polish

**Never cut:** the detail screen, the error path, the ghost and typewriter reveal, the byte
highlight, and the backup video.

---

## 10. Still open

- What is the submission deadline and what are the judging criteria?
- Does the brief require the `/api/items` name, or is `/api/sessions` fine?
- Is a public URL, a repo, a video, or all three required?
