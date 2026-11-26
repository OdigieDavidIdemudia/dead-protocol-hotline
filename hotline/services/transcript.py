"""Turn one recorded fixture into the annotated transcript the API and the sessions share."""

from __future__ import annotations

from ..protocol import parse_response, segment_line, segment_request
from .fixtures import Fixture


def segments_for(direction: str, raw: str) -> list[dict[str, object]]:
    if direction == "client":
        return [seg.as_dict() for seg in segment_request(raw)]
    if direction == "server":
        return [seg.as_dict() for seg in segment_line(raw)]
    return []


def build_replay(fixture: Fixture) -> dict[str, object]:
    parsed = parse_response(fixture.response) if fixture.response else None
    steps = [
        {
            "direction": step.direction,
            "raw": step.raw,
            "note": step.note,
            "bytes": len(step.raw.encode("utf-8")),
            "is_terminator": step.raw == ".\r\n",
            "segments": segments_for(step.direction, step.raw),
        }
        for step in fixture.steps
    ]
    return {
        "fixture": {
            "id": fixture.id,
            "label": fixture.label,
            "source": fixture.source,
            "provenance": fixture.provenance,
            "outcome": fixture.outcome,
            "error": fixture.error,
        },
        "target": {
            "host": fixture.host,
            "port": fixture.port,
            "selector": fixture.selector,
        },
        "summary": parsed.summary if parsed else None,
        "response": fixture.response,
        "steps": steps,
        "items": [item.as_dict() for item in parsed.items] if parsed else [],
    }