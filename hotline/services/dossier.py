"""Curator's dossier: one fixture exchange written out as Markdown or JSON.

Deterministic by construction: no timestamps, no ordering that depends on the
run. The same fixture always yields the same bytes. Every claim in the output
comes from the fixture file or from the pure protocol parser.
"""

from __future__ import annotations

import re
from typing import Any

from ..protocol import escape_wire, parse_response, segment_line, segment_request
from .fixtures import Fixture

_SAFE = re.compile(r"[^A-Za-z0-9._-]+")


def dossier_filename(fixture: Fixture, fmt: str) -> str:
    stem = _SAFE.sub("-", fixture.id).strip("-") or "exchange"
    return f"dossier-{stem}.{'md' if fmt == 'markdown' else 'json'}"


def build_dossier(fixture: Fixture) -> dict[str, Any]:
    """Structured dossier. The Markdown renderer works from this same dict."""
    parsed = parse_response(fixture.response) if fixture.response else None

    steps: list[dict[str, Any]] = []
    for index, step in enumerate(fixture.steps, start=1):
        if step.direction == "client":
            segments = segment_request(step.raw)
        elif step.direction == "server":
            segments = segment_line(step.raw)
        else:
            segments = []
        steps.append(
            {
                "n": index,
                "direction": step.direction,
                "raw": step.raw,
                "escaped": escape_wire(step.raw),
                "bytes": len(step.raw.encode("utf-8")),
                "note": step.note,
                "segments": [segment.as_dict() for segment in segments],
            }
        )

    return {
        "fixture": {
            "id": fixture.id,
            "label": fixture.label,
            "source": fixture.source,
            "provenance": fixture.provenance,
            "outcome": fixture.outcome,
            "error": dict(fixture.error),
        },
        "target": {"host": fixture.host, "port": fixture.port, "selector": fixture.selector},
        "summary": parsed.summary if parsed else None,
        "issues": list(parsed.issues) if parsed else [],
        "steps": steps,
        "items": [item.as_dict() for item in parsed.items] if parsed else [],
    }


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def render_markdown(dossier: dict[str, Any]) -> str:
    fixture = dossier["fixture"]
    target = dossier["target"]
    summary = dossier["summary"]
    selector_label = target["selector"] if target["selector"] else "(root)"

    out: list[str] = [
        f"# Dossier: {fixture['label']}",
        "",
        f"- Target: `{target['host']}:{target['port']}` selector `{selector_label}`",
        f"- Fixture: `{fixture['id']}`",
        f"- Source: {fixture['source']}",
        f"- Provenance: {fixture['provenance']}",
        f"- Outcome: {fixture['outcome']}",
        "",
        "This is a replayed fixture. No server was contacted.",
        "",
    ]

    if fixture["error"]:
        out += ["## Recorded error", ""]
        out += [f"- {key}: {value}" for key, value in sorted(fixture["error"].items())]
        out.append("")

    if summary:
        out += [
            "## Summary",
            "",
            f"- Kind: {summary['kind']}",
            f"- Bytes: {summary['byte_count']}",
            f"- Lines: {summary['line_count']}",
            f"- Entries: {summary['item_count']}",
            f"- Terminated by a period line: {'yes' if summary['terminated'] else 'no'}",
            "",
        ]

    out += ["## Exchange", ""]
    for step in dossier["steps"]:
        arrow = {"client": "client ->", "server": "server <-"}.get(step["direction"], "transport !")
        out += [f"### {step['n']:02d} {arrow} ({step['bytes']} bytes)", "", "```", step["escaped"], "```", ""]
        if step["note"]:
            out += [step["note"], ""]
        if step["segments"]:
            out += ["| Bytes | Field | Meaning |", "| --- | --- | --- |"]
            for seg in step["segments"]:
                shown = escape_wire(seg["text"]) or "(empty)"
                out.append(f"| `{_cell(shown)}` | {_cell(seg['label'])} | {_cell(seg['explain'])} |")
            out.append("")

    if dossier["items"]:
        out += ["## Decoded entries", "", "| # | Type | Display | Selector | Host:Port |", "| --- | --- | --- | --- | --- |"]
        for item in dossier["items"]:
            out.append(
                f"| {item['index']} | {_cell(item['type_char'])} {_cell(item['type_name'])} "
                f"| {_cell(item['display'])} | `{_cell(item['selector'])}` "
                f"| {_cell(item['host'])}:{item['port']} |"
            )
        out.append("")

    out += ["## Issues", ""]
    out += [f"- {issue}" for issue in dossier["issues"]] or ["None."]
    out.append("")
    return "\n".join(out)
