# Audio provenance and licensing

## Decision: the Suno tracks are not shipped

The four Suno tracks were generated on **Suno's free plan**. That plan is
**non-commercial**, and Kiroween's rules require the entrant to own or have permission for every
piece of music in the submission. The safe decision is therefore:

- **No Suno MP3 ships.** `hotline/static/audio/music/` contains no audio files.
- **No Suno track plays in the demo video.** The video is voiceover and captions only.
- **The app's score is synthesized at runtime** from the per-operator Web Audio profiles in
  `music.js`. No samples, no music files, no third-party music. The only MP3s in the repository are
  the short spoken-word narration clips described below.
- `hotline/songs.py` and `docs/songs-suno.md` remain as an **archive** of the generated work: titles,
  lyrics, prompts and Suno ids. They are not imported by the app and are not a distribution of the
  audio.

## Narration clips

`hotline/static/audio/*.mp3` (20 files, roughly 2–6 seconds each) are the intro's spoken narration.
They were generated from this project's own script with a text-to-speech voice. They are not music,
not Suno, and contain no third-party recordings. The demo video's voiceover is generated the same
way.

## The Kiroween rule

Read from <https://kiroween.devpost.com/rules> on 2026-11-26. The relevant clauses:

- **Video:** the demonstration video “must not include third party trademarks, or copyrighted music
  or other material unless the Entrant has permission to use such material.”
- **Submission ownership:** the submission must be the entrant’s original work, solely owned by the
  entrant, and must not violate copyright or other IP rights.
- **Third-party integrations:** the entrant must be authorized to use any third-party SDK, API or
  data under its terms.

This does **not** ban AI-generated music. It requires that the entrant owns, or has permission to
use, every track in the video and repository. Suno's free plan does not grant commercial use, so the
tracks are not in the submission.

## What ships now

| Context | Audio |
| --- | --- |
| Landing, intro, workspace | Synthesized Web Audio profiles; no files |
| Persona modules | No per-persona song player; the accent and the synthesized score carry the identity |
| Narration | The synthesized score ducks under speech through the existing gain/master path |
| Demo video | Voiceover and burned-in captions only; no music bed |

The `music.js` file player is dormant: `TRACKS` is empty, so `start()` falls through to the synth
profiles (`operator`, `archivist`, `exorcist`, `speedrunner`, plus `menu`, `workspace`, `success`,
`error`). The smart-ducking code still adjusts the synth master and the narration events still drive
it.

## Archive: the removed tracks

These are **not shipped**. They are recorded here so the work and its provenance are not lost, and
so a future licensed release can be checked against the original ids.

| File (removed) | Title | Persona | Length | Suno track id |
| --- | --- | --- | --- | --- |
| `operator.mp3` | The Line Is Still Open | The Night Operator | 3:18 | `c9ce4416-99ba-490e-a354-f9de7ea4e668` |
| `archivist.mp3` | Every Byte a Burial Ground | The Archivist | 3:28 | `53586474-3caa-44a8-81f5-2b2f9799bf9c` |
| `exorcist.mp3` | Do Not Trust the Info Line | The Exorcist | 3:33 | `3b27ae21-4dc4-4e28-b1eb-aad1c667a4cb` |
| `speedrunner.mp3` | Any% No Browser (Main Theme) | The Speedrunner | 2:31 | `a5c063c6-9d1a-415f-a87b-b1f87516b464` |

The `speedrunner.mp3` ID3 title was corrected from `Do Not Trust the Info Line` (a Suno metadata
mix-up) to `Any% No Browser (Main Theme)`. The embedded lyrics were already the Speedrunner set.

The lyrics and prompts are in `hotline/songs.py` and `docs/songs-suno.md`.

## If a paid Suno plan is purchased later

If the project later moves to a paid Suno plan with commercial-use rights:

1. Keep the receipt, plan name and date.
2. Re-add the four files and the `TRACKS` map in `music.js`.
3. Restore the persona theme strips and the workspace theme control if wanted.
4. Update this file to say “shipped under Suno [plan]” and link the receipt.
5. Re-render the video with the music bed only after the licence is confirmed.

Do not re-add the files on the free plan.

## History note — read this before submitting

The tracks were committed earlier in the project and removed from the current tree on 2026-11-26.
The **GitHub repository was deleted and recreated with a clean history** on 2026-11-26; the first
commit is the submission snapshot, so no old commits or MP3 objects are retained. The current tree,
the production alias and the rebuilt video contain no Suno MP3s.

On 2026-11-27, the **eight old Vercel deployments that still served the removed MP3s were deleted**.
Every checked deployment URL now returns 404 for `/static/audio/music/operator.mp3`; the production
alias is unchanged and still returns 404.

Do not claim the project never contained the tracks. Say “the tracks were removed from the
submission on free-tier licensing grounds, and the repository history was reset.”

## Claims to keep honest

- The app has no third-party music and no music files; the score is synthesized. The MP3s in
  `hotline/static/audio/` are the project's own TTS narration clips, not songs.
- The video has no third-party music; it is voiceover and captions.
- `docs/songs-suno.md` and `hotline/songs.py` are an archive, not shipped audio.
- The code is MIT; the archive lyrics/prompts are the author's own text. The MIT licence does not
  need to cover the removed audio because the audio is not in the repository.
- The app still makes no outbound network calls. Suno was used offline to author the removed files;
  the runtime never contacts Suno.
