"""Personas for the cold open and the guided mission.

Each persona is a voice, a colour, one rule and one mission. The intro text is authored,
not generated: a deterministic scene beats a fake one. The mission target is data, not a
constant in the client, so four operators can chase four different records on the same
dead protocol.
"""

from __future__ import annotations

from typing import TypedDict


class Mission(TypedDict):
    title: str
    target: str
    target_step: str
    target_cta: str
    follow: str  # empty when the mission is a single dial
    follow_from_hint: bool  # derive the second dial from the server's error text
    follow_step: str
    follow_cta: str  # empty for a hint-driven follow; the client fills in the path


class Persona(TypedDict):
    id: str
    name: str
    tagline: str
    accent: str
    stat: str
    stat_value: str
    pitch: float
    step_limit: int  # 0 means no limit
    needs_dossier: bool  # the mission is not done until a dossier is downloaded
    mission: Mission
    lines: list[str]


PERSONAS: list[Persona] = [
    {
        "id": "operator",
        "name": "The Night Operator",
        "tagline": "Deadpan. Efficient. On shift since 1994.",
        "accent": "#ff7a1a",
        "stat": "Line",
        "stat_value": "6 steps",
        "pitch": 0.7,
        "step_limit": 6,
        "needs_dossier": False,
        "mission": {
            "title": "Mission: recover the old catalogue",
            "target": "/old/catalogue.txt",
            "target_step": "Dial",
            "target_cta": "Dial the catalogue",
            "follow": "",
            "follow_from_hint": True,
            "follow_step": "Follow what the server tells you",
            "follow_cta": "",
        },
        "lines": [
            "03:12. The switchboard is cold.",
            "One line still rings: GOPHER:70.",
            "Decommissioned in 1998. Nobody told the server.",
            "Tonight's job: recover /old/catalogue.txt before the line drops.",
            "Pick up.",
        ],
    },
    {
        "id": "archivist",
        "name": "The Archivist",
        "tagline": "Nothing is lost if you write it down.",
        "accent": "#ffc23d",
        "stat": "Provenance",
        "stat_value": "required",
        "pitch": 0.9,
        "step_limit": 0,
        "needs_dossier": True,
        "mission": {
            "title": "Mission: document how the bridge works",
            "target": "/how-gopher-works.txt",
            "target_step": "Dial",
            "target_cta": "Dial the page",
            "follow": "",
            "follow_from_hint": False,
            "follow_step": "",
            "follow_cta": "",
        },
        "lines": [
            "This catalogue exists in exactly one place.",
            "Its client died in 1997. The server kept serving into the dark.",
            "You have no browser. You have a selector and a terminal.",
            "Record every byte. Someone will need the provenance.",
            "Begin.",
        ],
    },
    {
        "id": "exorcist",
        "name": "The Exorcist",
        "tagline": "The server is not haunted. Probably.",
        "accent": "#ff3b5c",
        "stat": "Line",
        "stat_value": "4 steps",
        "pitch": 0.5,
        "step_limit": 4,
        "needs_dossier": False,
        "mission": {
            "title": "Mission: read the page that will not die",
            "target": "/dot-stuffing.txt",
            "target_step": "Dial",
            "target_cta": "Dial the dotted page",
            "follow": "",
            "follow_from_hint": False,
            "follow_step": "",
            "follow_cta": "",
        },
        "lines": [
            "The machine is still warm.",
            "Something answers on port 70, and it answers in menus.",
            "Do not trust the info lines. They lie politely.",
            "Get the file out before it notices you.",
            "Go.",
        ],
    },
    {
        "id": "speedrunner",
        "name": "The Speedrunner",
        "tagline": "Any% no browser.",
        "accent": "#7cf07c",
        "stat": "Best",
        "stat_value": "4 steps",
        "pitch": 1.2,
        "step_limit": 4,
        "needs_dossier": False,
        "mission": {
            "title": "Mission: any% the archive",
            "target": "/about",
            "target_step": "Dial",
            "target_cta": "Dial /about directly",
            "follow": "",
            "follow_from_hint": False,
            "follow_step": "",
            "follow_cta": "",
        },
        "lines": [
            "Target: /old/catalogue.txt. Entry: port 70.",
            "Every step counts. Every menu is a detour.",
            "Personal best: four selectors.",
            "The line does not wait.",
            "Go.",
        ],
    },
]


def get_persona(persona_id: str | None) -> Persona:
    for persona in PERSONAS:
        if persona["id"] == persona_id:
            return persona
    return PERSONAS[0]
