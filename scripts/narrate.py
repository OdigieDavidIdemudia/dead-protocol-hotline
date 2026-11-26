"""Pre-render the narration into static audio files.

Why a script instead of a runtime API: the deployed app must work with no keys, no network calls to
a voice provider, and no per-judge cost. Generate once, commit the mp3s, serve them as static files.

Providers:
  edge        free neural voices, no API key (default)
  elevenlabs  set ELEVENLABS_API_KEY, then run with --provider elevenlabs

The manifest is read by the app at startup and attached to each persona, so the page needs no fetch.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hotline.personas import PERSONAS  # noqa: E402

OUT = ROOT / "hotline" / "static" / "audio"

# Neural stock voices. Never clone a real person's voice without written consent.
VOICES = {
    "operator": {"voice": "en-GB-RyanNeural", "rate": "-6%", "pitch": "-6Hz"},
    "archivist": {"voice": "en-GB-SoniaNeural", "rate": "-4%", "pitch": "-2Hz"},
    "exorcist": {"voice": "en-US-ChristopherNeural", "rate": "-10%", "pitch": "-26Hz"},
    "speedrunner": {"voice": "en-US-AriaNeural", "rate": "+12%", "pitch": "+14Hz"},
}

# ElevenLabs stock voice ids (public library voices, not cloned).
ELEVEN_VOICES = {
    "operator": "onwK4e9ZLuTAKqWW03F9",   # Daniel
    "archivist": "EXAVITQu4vr4xnSDxMaL",  # Sarah
    "exorcist": "JBFqnCBsd6RMkjVDRZzb",   # George
    "speedrunner": "TX3LPaxmHKxFdv7VOQHJ",  # Liam
}


async def synth_edge(text: str, persona_id: str, path: Path) -> None:
    import edge_tts

    config = VOICES[persona_id]
    communicate = edge_tts.Communicate(
        text,
        config["voice"],
        rate=config["rate"],
        pitch=config["pitch"],
    )
    await communicate.save(str(path))


async def synth_eleven(text: str, persona_id: str, path: Path) -> None:
    import httpx

    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        raise SystemExit("ELEVENLABS_API_KEY is not set")

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVEN_VOICES[persona_id]}"
    payload = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {"stability": 0.45, "similarity_boost": 0.75, "style": 0.3},
    }
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(url, json=payload, headers={"xi-api-key": key})
        response.raise_for_status()
        path.write_bytes(response.content)


async def main(provider: str, only: str | None) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, list[str]] = {}

    for persona in PERSONAS:
        persona_id = persona["id"]
        if only and only != persona_id:
            continue
        files: list[str] = []
        for index, line in enumerate(persona["lines"], start=1):
            name = f"{persona_id}-{index:02d}.mp3"
            path = OUT / name
            if provider == "elevenlabs":
                await synth_eleven(line, persona_id, path)
            else:
                await synth_edge(line, persona_id, path)
            files.append(f"/static/audio/{name}")
            print(f"  {name:<28} {path.stat().st_size // 1024} KB")
        manifest[persona_id] = files

    manifest_path = OUT / "manifest.json"
    existing = {}
    if manifest_path.exists():
        existing = json.loads(manifest_path.read_text(encoding="utf-8"))
    existing.update(manifest)
    manifest_path.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")
    print(f"\nmanifest: {manifest_path.relative_to(ROOT)}")
    print(f"provider: {provider}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pre-render the intro narration.")
    parser.add_argument("--provider", choices=["edge", "elevenlabs"], default="edge")
    parser.add_argument("--only", help="Render a single persona id")
    args = parser.parse_args()
    asyncio.run(main(args.provider, args.only))
