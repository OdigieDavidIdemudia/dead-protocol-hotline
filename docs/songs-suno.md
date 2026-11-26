# Suno song scripts — four themes

> **Archive only — not shipped.** The four tracks were generated on Suno's free, non-commercial
> plan and removed from the submission. The app uses the synthesized Web Audio score; the demo video
> is voiceover and captions only. See [`docs/audio-licensing.md`](audio-licensing.md) before
> re-adding audio.

One song per persona. Each song is the same event — recovering `/old/catalogue.txt` from
`gopher:70` — told from that operator's point of view, which matches the four guided missions.

| Persona | `music.js` profile | Song | Role in the night |
| --- | --- | --- | --- |
| The Night Operator | `operator` | **The Line Is Still Open** | The shift worker who keeps answering |
| The Archivist | `archivist` | **Provenance** | The one who records it |
| The Exorcist | `exorcist` | **Do Not Trust the Info Line** | The one who thinks it is haunted |
| The Speedrunner | `speedrunner` | **Any% No Browser** | The one who treats it as a level |

The `menu`, `workspace`, `success` and `error` cues stay as the existing Web Audio synthesis. These
four replace the persona themes only.

---

## What Suno needs

Use **Custom mode**. Each song has four copy-paste blocks: **Title**, **Style**, **Exclude styles**
(optional but recommended), and **Lyrics**.

| Field | Required | Notes |
| --- | --- | --- |
| Title | Yes | Plain text, no quotes needed |
| Style of Music | Yes | Keep it under ~200 characters. Older models hard-cap at 200; newer ones accept more, and these fit either way |
| Lyrics | Yes | Bracketed tags only (`[Verse 1]`, `[Chorus]`…). Do not put production notes in this box — Suno may sing them |
| Exclude Styles | No | Cuts the most common failure mode per song |
| Instrumental | **Off** | These are vocal songs. Make a second pass with it **On** for in-app background |
| Model | Latest available | Section tags and exclusions behave better on v4.5+ |

Generation habits that save credits:

- Generate 2–4 takes per song and keep the best. Do not keep rerolling the first 15 seconds; use
  **Replace Section** on the weak part.
- Keep each section 4–8 lines. These are written that way.
- Target 2:00–2:45. If a take runs long, trim in the editor rather than adding more lyrics.
- Check the pronunciation of **Gopher** (GO-fer) and **GIF**. If it fails, use Replace Section on
  that line or add `clear English diction` to the Style box.
- A free Suno account is **non-commercial**. A public demo and a submission video are promotional
  use; if you want to be strict about the rules, generate on a paid plan and keep the receipt.
  Record the plan, date and track IDs in `docs/audio-licensing.md` if these ship.

---

## 1. The Night Operator — “The Line Is Still Open”

**Title**

```text
The Line Is Still Open
```

**Style of Music**

```text
dark minimal synthwave, 72 BPM, male baritone speak-sing, analog synth bass, telephone clicks, tape hiss, haunted late-night lounge, sparse, dry
```

**Exclude Styles**

```text
EDM, trap, bright pop, female vocals, guitar solo
```

**Lyrics**

```text
[Intro]
[Spoken] Three twelve. The switchboard is cold.

[Verse 1]
One lamp blinking in an empty room
One line ringing from a rented tomb
Gopher dot example, port seventy
Decommissioned in ninety-eight, nobody told the machine

[Pre-Chorus]
No handshake, no hello
Just a selector and a place to go

[Chorus]
The line is still open, the client is gone
Send a character and the menu comes on
Carriage return, line feed
That's the whole conversation you need
The line is still open, the server still speaks
A period on its own ends the stream
No browser, no header, no home
Just a dead protocol calling you home

[Verse 2]
Type one is a menu, type zero is a page
Type seven is a question you ask in the age
Type three is a refusal with a smile and a tab
Empty selector, placeholder host, don't ask

[Bridge]
I've been on shift since ninety-four
Answering phones that don't ring anymore
Every byte a name, every name a ghost
I write it down so it isn't lost

[Chorus]
The line is still open, the client is gone
Send a character and the menu comes on
Carriage return, line feed
That's the whole conversation you need
The line is still open, the server still speaks
A period on its own ends the stream
No browser, no header, no home
Just a dead protocol calling you home

[Outro]
[Spoken] Pick up. Dial the dark. Record what it says.
The line is still open.
```

---

## 2. The Archivist — “Provenance”

**Title**

```text
Provenance
```

**Style of Music**

```text
ambient chamber ballad, 82 BPM, female close-mic contralto, felt piano, music box, cello swells, tape hiss, no drums, fragile, precise
```

**Exclude Styles**

```text
drums, rock, EDM, autotune, male vocals
```

**Lyrics**

```text
[Intro]
[Spoken] This catalogue exists in exactly one place.

[Verse 1]
A client died in ninety-seven, left no trace
The server kept serving into the dark
One menu still open, one wound in the archive
One file with a name and a place to start

[Pre-Chorus]
You have no browser, you have a line
A selector, a terminal, a little time

[Chorus]
Write it down, write it down
Nothing is lost if you write it down
Provenance, provenance
Every byte a burial ground

[Verse 2]
Dot-stuff the period, double the dot
So a line that is only a period is not the end of the thought
Tabs are the seams, C R L F is the thread
A period alone is the voice of the dead

[Bridge]
I don't need the server to answer me sweet
I need the record, the date, and the feet
Of every packet that ever came through
So the next one knows what the machine knew

[Chorus]
Write it down, write it down
Nothing is lost if you write it down
Provenance, provenance
Every byte a burial ground

[Outro]
[Spoken] Authored. Recorded. Not a capture.
Write it down.
```

---

## 3. The Exorcist — “Do Not Trust the Info Line”

**Title**

```text
Do Not Trust the Info Line
```

**Style of Music**

```text
horror industrial doom, 52 BPM, deep male whispered growl, heartbeat kick, detuned cello, wind, tritone drone, slow, cinematic
```

**Exclude Styles**

```text
pop, upbeat, clean vocals, major key, rap
```

**Lyrics**

```text
[Intro]
[Whisper] The machine is still warm.

[Verse 1]
Something answers on port seventy
Something old that shouldn't be
It answers in menus, it answers in kind
A ghost with a type character and a question mark mind

[Pre-Chorus]
It says it's only text, it says it's only code
But the menu knows your selector and it knows the road

[Chorus]
Do not trust the info line
It lies politely, it lies in time
Something answers on port seventy
Something old that shouldn't be

[Verse 2]
Type three is an error, a polite little hex
Try slash about instead, and I follow it next
The info lines smile with an empty host
Placeholder ghosts raising a toast

[Bridge]
Get the file out before it notices you
Don't read the menu twice, don't follow the queue
The period ends it, the period is a door
Close it behind you, don't ask what for

[Chorus]
Do not trust the info line
It lies politely, it lies in time
Something answers on port seventy
Something old that shouldn't be

[Outro]
[Whisper] The server is not haunted.
Probably.
```

---

## 4. The Speedrunner — “Any% No Browser”

**Title**

```text
Any% No Browser
```

**Style of Music**

```text
chiptune drum and bass, 174 BPM, fast androgynous rap-sing, square lead arpeggios, breakbeats, coin SFX, energetic, dry
```

**Exclude Styles**

```text
ambient, ballad, slow, distortion, male baritone
```

**Lyrics**

```text
[Intro]
[Instrumental Break]

[Verse 1]
Target slash old slash catalogue dot text
Port seventy, no detour, no rest
Every menu is a trap, every info line a tax
I don't read the lore, I just follow the facts

[Pre-Chorus]
One dial, one answer, one tab
Speed is a language, the line is the map

[Chorus]
Any percent, no browser, no map
Four selectors and I'm not coming back
Type three says try slash about, that's the route
Dial it, grab it, dossier, out

[Verse 2]
Dot-stuffed period, don't trip on the dot
Type zero is the file, type three is the spot
No handshake, no header, no waiting around
The menu is a level and I'm clearing it now

[Bridge]
Personal best: four steps to the prize
No clock on the wall, just the look in its eyes
The line doesn't wait and it doesn't forgive
Dial it again, that's how you live

[Chorus]
Any percent, no browser, no map
Four selectors and I'm not coming back
Type three says try slash about, that's the route
Dial it, grab it, dossier, out

[Outro]
[Shout] Any percent. No browser. Run it back.
```

---

## Current state: removed from the submission

The four Suno tracks are **not shipped**:

- `hotline/static/audio/music/` contains no MP3s.
- `music.js` has `const TRACKS = {}`; `start()` falls through to the synthesized per-operator
  profiles.
- The persona theme strips and the workspace theme button are removed. The operator accent and the
  synthesized score still distinguish the four voices.
- The demo video is voiceover and captions only; no music bed.
- `hotline/songs.py` and this file are an archive of the lyrics, prompts and Suno ids.

### If the project later moves to a paid Suno plan

1. Keep the receipt, plan name and date.
2. Re-add the four files and the `TRACKS` map in `music.js`.
3. Restore the persona theme strips and the workspace control if wanted.
4. Update `docs/audio-licensing.md` to say “shipped under Suno [plan]” and link the receipt.
5. Re-render the video with the music bed only after the licence is confirmed.

Do not re-add the files on the free plan.
