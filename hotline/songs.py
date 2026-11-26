"""Archive of the four Suno themes. The audio is not shipped.

The tracks were generated on Suno's free, non-commercial plan, so they were removed from the
submission: no MP3 lives in the repository, and the app uses the synthesized Web Audio score in
`music.js`. This module keeps the titles, lyrics, prompts and Suno ids as an archive so the work is
not lost and a future licensed release can be checked against the originals.

See `docs/audio-licensing.md` before re-adding audio.
"""

from __future__ import annotations

from typing import TypedDict


class Song(TypedDict):
    id: str
    persona: str
    title: str
    file: str
    duration: str
    suno_id: str
    hook: str
    blurb: str
    lyrics: str


SONGS: list[Song] = [
    {
        "id": "operator",
        "persona": "The Night Operator",
        "title": "The Line Is Still Open",
        "file": "/static/audio/music/operator.mp3",
        "duration": "3:18",
        "suno_id": "c9ce4416-99ba-490e-a354-f9de7ea4e668",
        "hook": "The line is still open, the client is gone / Send a character and the menu comes on",
        "blurb": "A deadpan switchboard ballad at 72 BPM. The shift worker who never got the "
        "decommission notice, still answering in menus.",
        "lyrics": """[Intro]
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
The line is still open.""",
    },
    {
        "id": "archivist",
        "persona": "The Archivist",
        "title": "Every Byte a Burial Ground",
        "file": "/static/audio/music/archivist.mp3",
        "duration": "3:28",
        "suno_id": "53586474-3caa-44a8-81f5-2b2f9799bf9c",
        "hook": "Write it down, write it down / Nothing is lost if you write it down",
        "blurb": "An ambient chamber ballad at 82 BPM. Felt piano, music box and tape hiss for "
        "the operator whose win condition is the dossier.",
        "lyrics": """[Intro]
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
Write it down.""",
    },
    {
        "id": "exorcist",
        "persona": "The Exorcist",
        "title": "Do Not Trust the Info Line",
        "file": "/static/audio/music/exorcist.mp3",
        "duration": "3:33",
        "suno_id": "3b27ae21-4dc4-4e28-b1eb-aad1c667a4cb",
        "hook": "Do not trust the info line / It lies politely, it lies in time",
        "blurb": "Horror industrial doom at 52 BPM. Heartbeat kick, detuned cello and a warning "
        "about the friendly-looking type i lines.",
        "lyrics": """[Intro]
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
Probably.""",
    },
    {
        "id": "speedrunner",
        "persona": "The Speedrunner",
        "title": "Any% No Browser (Main Theme)",
        "file": "/static/audio/music/speedrunner.mp3",
        "duration": "2:31",
        "suno_id": "a5c063c6-9d1a-415f-a87b-b1f87516b464",
        "hook": "Any percent, no browser, no map / Four selectors and I'm not coming back",
        "blurb": "Chiptune drum and bass at 174 BPM. The app's main theme and the shortest route "
        "to /old/catalogue.txt.",
        "lyrics": """[Intro]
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
[Shout] Any percent. No browser. Run it back.""",
    },
]
