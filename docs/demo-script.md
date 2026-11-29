# Demo script — judge cut (78 seconds)

A product-first cut for the Kiroween judges: the app is working by **0:12**, the transcript is
explained by **0:30**, and Kiro is on screen from **1:05**. 1920×1080, voiceover and burned-in
captions, **no music**. Every action below exists in the live app.

The sentence to land: **you dial a dead server, and the hotline explains every byte it said back.**

---

## The 30-second answer

Use this in the submission description and the first reply to a judge.

- **What:** a Gopher client that replays a dead server and explains every byte of the exchange — the
  request line, the type character, the TAB fields, the period terminator, and the provenance.
- **Who:** people learning protocols, maintainers of legacy systems, and anyone who wants to see how
  the early web actually worked.
- **Why:** the clients are disappearing, but the wire format and the explanations should not. Every
  run ends with a portable Markdown/JSON dossier, and the fixture format is documented so other
  people can add targets.
- **Try it:** <https://dead-protocol-hotline.vercel.app> — pick the Night Operator and dial twice.

**Built with:** Python, FastAPI, SQLite, Typer, pytest/Hypothesis, vanilla JS/CSS, and **Kiro**
(spec, steering, hooks, a read-only custom verifier agent, and the Kiro CLI).

---

## Preflight (do this before every take)

1. **Warm the deployed app.** Open <https://dead-protocol-hotline.vercel.app/health>, then
   `/workspace`, and run `/old/catalogue.txt` once. A cold API call can take ~3.5s; do not let that
   land in the take.
2. **Clean profile.** Incognito window or a fresh browser profile. Open `/intro?reset=1` once to
   clear the saved persona.
3. **Size.** 1600×900 recorded and scaled to 1920×1080. The transcript is 11px; do not record it at
   100% and shrink it in the edit.
4. **Audio.** The app's narrator is **off**; the video uses a recorded voiceover and burned-in
   captions only. No music bed.
5. **Quiet machine.** Close notifications, other tabs, and anything that can pop over the browser.
6. **Second monitor.** Keep the voiceover lines below open.

If the app is cold, the first dial shows “Dialling…” for a few seconds. That is the free tier, not
a bug. Warm it before recording.

---

## The 78-second cut

| Time | On screen | Voiceover | Caption |
| --- | --- | --- | --- |
| 0:00 | Landing: **The line is still open.** | Gopher was the web before the web. | Gopher was the web before the web. |
| 0:05 | Workspace: the Night Operator mission; the ghost guide appears | The job: recover a catalogue the archive retired in 1998. | The job: recover a catalogue the archive retired in 1998. |
| 0:11 | Click **Dial the catalogue** | A selector, then two bytes of CRLF. That is the whole request. | A selector, then two bytes of CRLF. |
| 0:17 | Type 3 reply lands; ghost guide points at `/about`; error copy: “The line is dead. It is also being polite.” | Type 3 is an error. The server refuses politely, and leaves a path. | Type 3 is an error. It still leaves a path. |
| 0:23 | Click **Dial /about**; **Recovered in 2 steps** | Follow the path. Two steps. | Follow the path. Two steps. |
| 0:28 | Scroll to the raw transcript and decoded menu | The transcript is the product. Type 0 is text. A period line ends the item, not the connection. | Type 0 is text. A period line ends the item. |
| 0:41 | **Break it**: intact response, one tab highlighted | Now break it. Delete one tab. | Now break it. Delete one tab. |
| 0:45 | Parser complaint: expected 4 fields, found 3 | Expected four TAB-separated fields. Found three. | Expected 4 TAB-separated fields. Found 3. |
| 0:51 | **Markdown** dossier export, rendered | The dossier is the record: the bytes, the meaning of each field, and the provenance. | The dossier: bytes, field meanings, provenance. |
| 1:05 | Kiro slide: spec, steering, hooks, verifier | The protocol was specified in Kiro: steering, hooks, a read-only verifier. Its final report is clean. | Specified in Kiro. The verifier's final report is clean. |
| 1:11 | Landing close | Every byte explained. Zero live connections. | Every byte explained. Zero live connections. |

End at **1:18**. If a beat runs long, trim the explanation, not the dial, the parser complaint, or
the Kiro slide.

---

## Voiceover only (teleprompter)

> Gopher was the web before the web.
>
> The job: recover a catalogue the archive retired in 1998.
>
> A selector, then two bytes of CRLF. That is the whole request.
>
> Type 3 is an error. The server refuses politely, and leaves a path.
>
> Follow the path. Two steps.
>
> The transcript is the product. Type 0 is text. A period line ends the item, not the connection.
>
> Now break it. Delete one tab.
>
> Expected four TAB-separated fields. Found three.
>
> The dossier is the record: the bytes, the meaning of each field, and the provenance.
>
> The protocol was specified in Kiro: steering, hooks, a read-only verifier. Its final report is
> clean.
>
> Every byte explained. Zero live connections.

---

## How this cut was captured

- Local app at `http://127.0.0.1:8005`, Chromium at 1600×900, scaled to 1920×1080.
- The actions are real DOM actions: the dial, the hint click, the tab deletion and the Markdown
  download all run against the app.
- The ghost guide is real DOM state: it appears after 2.5s idle, points at the allowed next action,
  and hides on the next click. The video captures it in the workspace and after the type 3 reply.
- The Kiro slide reads the actual `.kiro/specs/`, `.kiro/steering/`, `.kiro/hooks/` and
  `.kiro/agents/` files, and reports the clean result of `docs/evidence/02-verifier-agent.txt`.
- Voiceover is rendered locally; captions are burned in. The app's own narrator is off.
- No music. The Suno tracks are not in the video; see `docs/audio-licensing.md`.

---

## Score

The app's per-operator score is synthesized with the Web Audio API. No Suno track ships: the account
is on the free, non-commercial tier, so the four tracks were removed from the submission.

- Use **voiceover and captions only** in the video. No music bed.
- If you later license a track, document the licence and add it to the edit deliberately.
- Do not use the archived Suno mixes in the submission video.

---

## If something goes wrong

- **Hint looks disabled:** that is deliberate. It enables when the first transcript finishes
  revealing; wait for it, then click once.
- **First dial is slow:** warm the API before the take. A 3–5s cold start is the free tier.
- **“The line dropped” after the catalogue:** the mission is working. The status is the general
  error copy; the quote and the **Dial /about** button are the intended path.
- **Persona is wrong:** open `/intro?reset=1` and pick again.
- **Break it shows no issue:** make sure you deleted a literal `\t` escape, not a space, and wait
  for the debounce.
- **Dossier download does not appear:** the link appears only after a run; use the Markdown button
  inside the mission.

---

## What not to claim

- Do not call any exchange a capture. Every fixture says “Not a packet capture”; the dossier repeats
  it.
- The intro story, the 1998 date and the operators are authored fiction. Say “authored” if asked.
- Do not describe Kiro usage beyond `KIRO_USAGE.md`. The verifier transcript is real; the IDE hook
  and MCP screenshots are still pending.
- The Suno tracks were removed from the submission; the app uses a synthesized score. Do not claim
  a licensed soundtrack or use the archived mixes in the video.

---

## 30-second social cut

| Time | On screen | Voiceover |
| --- | --- | --- |
| 0:00 | Landing | Gopher was the web before the web. |
| 0:04 | Mission and type 3 error | Dial a retired catalogue. The server leaves a path. |
| 0:12 | Recovered, transcript | Two steps. Every byte explained. |
| 0:19 | Break it, parser complaint | Delete one tab. The parser says what died. |
| 0:25 | Dossier and Kiro slide | The record, with provenance. Specified and verified in Kiro. |
| 0:29 | Close | Every byte explained. Zero live connections. |
