# Demo script — final cut (target 2:50)

One path, nothing off-script. The recording should show one complete mission, one "aha" in the
transcript, one broken byte, and the dossier. Everything below exists in the app today.

The sentence to land: **you dial a dead server, and the hotline explains every byte it said back.**

---

## Preflight (do this before every take)

1. **Warm the deployed app.** Open <https://dead-protocol-hotline.vercel.app/health>, then
   `/workspace`, and run `/old/catalogue.txt` once. A cold API call can take ~3.5s; do not let that
   land in the take.
2. **Clean profile.** Incognito window or a fresh browser profile. Open `/intro?reset=1` once to
   clear the saved persona.
3. **Size.** 1440×900 or 1920×1080 at 110–125% browser zoom. The transcript is 11px; do not record
   it at 100% and shrink it in the edit.
4. **Audio.** Narrator **off** if you are doing your own voiceover. The in-app score is synthesized;
   the final video uses voiceover and burned-in captions only. Do not add a music bed unless it is
   licensed and documented.
5. **Quiet machine.** Close notifications, other tabs, and anything that can pop over the browser.
6. **Second monitor.** Keep this file open on the voiceover lines only.

If the app is cold, the first dial will show “Dialling…” for a few seconds. That is the free tier,
not a bug. Warm it before recording.

---

## The 2:50 cut

| Time | On screen | Say |
| --- | --- | --- |
| 0:00 | Landing page, hero and sample exchange | “Gopher was the web before the web. Its servers are still out there. Its clients are gone.” |
| 0:08 | Scroll to the sample, then back to the hero | “This is Dead Protocol Hotline. It replays an authored exchange and explains every byte of it.” |
| 0:16 | Click **Begin the story** | “Four operators. One dead line. I’m taking the Night Operator.” |
| 0:24 | Click **The Night Operator**; the cold open starts | “The job: recover a catalogue the archive retired in 1998.” |
| 0:32 | Let two lines type, then **Skip intro** | “Every operator has a theme. The line is still open.” |
| 0:38 | Click **Enter the hotline** | “The mission is the first run. The only clue is whatever the server says.” |
| 0:45 | Workspace. Point at the mission panel and the dark switchboard | “Six steps. The switchboard is a recorded board, not a live server.” |
| 0:52 | Click **Dial the catalogue** | “A selector, then two bytes of CRLF. That is the whole request.” |
| 1:00 | The type 3 reply lands. Point at the quote and the hint | “Type 3 is an error. The server refuses politely, and leaves a path: /about.” |
| 1:10 | Click **Dial /about** | “The path came from the reply bytes, not from us.” |
| 1:18 | Green lamp, “Recovered in 2 steps” | “Two steps. The lamp keeps the colour of what the fixture says.” |
| 1:25 | Hover a type character, then the selector, then the final period in the transcript | “Type 0 is a text file. The selector is what the client sends back. A line holding only a period ends the item, not the connection.” |
| 1:40 | Scroll to **Break it**. Delete one tab | “Now break it. Delete one tab.” |
| 1:48 | Read the parser complaint | “Expected four TAB-separated fields. Found three. The parser says exactly what changed.” |
| 1:58 | **Restore original**, then delete the final `.\r\n` line | “Drop the final period and the client cannot tell a short item from a cut-off one.” |
| 2:10 | **Restore original** | “The parser is strict because the protocol is strict.” |
| 2:16 | Scroll to the dossier buttons in the mission. Click **Markdown** | “The dossier is the record: the bytes, the meaning of each field, and the provenance.” |
| 2:28 | Show the downloaded file name, then the footer | “Authored, not captured. No live Gopher server is contacted.” |
| 2:36 | Back to the workspace, theme strip in the persona module | “The protocol was specified in Kiro. A read-only verifier checks the wire rules, fixture honesty and the no-socket claim. Its final report is clean.” |
| 2:46 | Landing or footer line | “Every byte explained. Zero live connections.” |

Target 2:50. If a beat runs long, trim the apology lines, not the transcript or the parser complaint.

---

## Voiceover only (teleprompter)

Use this block if you want a clean read without the table.

> Gopher was the web before the web. Its servers are still out there. Its clients are gone.
>
> This is Dead Protocol Hotline. It replays an authored exchange and explains every byte of it.
>
> Four operators. One dead line. I’m taking the Night Operator.
>
> The job: recover a catalogue the archive retired in 1998.
>
> Every operator has a theme. The line is still open.
>
> The mission is the first run. The only clue is whatever the server says.
>
> Six steps. The switchboard is a recorded board, not a live server.
>
> A selector, then two bytes of CRLF. That is the whole request.
>
> Type 3 is an error. The server refuses politely, and leaves a path: /about.
>
> The path came from the reply bytes, not from us.
>
> Two steps. The lamp keeps the colour of what the fixture says.
>
> Type 0 is a text file. The selector is what the client sends back. A line holding only a period ends the item, not the connection.
>
> Now break it. Delete one tab.
>
> Expected four TAB-separated fields. Found three. The parser says exactly what changed.
>
> Drop the final period and the client cannot tell a short item from a cut-off one.
>
> The parser is strict because the protocol is strict.
>
> The dossier is the record: the bytes, the meaning of each field, and the provenance.
>
> Authored, not captured. No live Gopher server is contacted.
>
> The protocol was specified in Kiro. A read-only verifier checks the wire rules, fixture honesty and the no-socket claim. Its final report is clean.
>
> Every byte explained. Zero live connections.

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

## 45-second social cut

| Time | On screen | Say |
| --- | --- | --- |
| 0:00 | Hero | “Gopher was the web before the web. Its clients are gone.” |
| 0:05 | Mission, catalogue error, hint | “Dial a retired catalogue. Read the server’s own hint.” |
| 0:15 | Recovered, transcript | “Two steps. Every byte explained.” |
| 0:25 | Break it, parser complaint | “Delete one tab. The parser tells you what died.” |
| 0:35 | Dossier download | “The record, with provenance. Authored, not captured.” |
| 0:42 | Footer | “Every byte explained. Zero live connections.” |
