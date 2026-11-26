"""FastAPI application factory.

Health, the landing page, the replay/analyze/dossier endpoints, the workspace, and the
saved-session API (`api/`). Domain errors become HTTP responses here and nowhere else.
"""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from sqlalchemy import text

from .api import auth as auth_api
from .api import items as items_api
from .config import Settings, get_settings
from .db import create_all, make_engine, make_session_factory
from .errors import HotlineError
from .personas import PERSONAS
from .protocol import (
    BadSelector,
    parse_response,
    segment_line,
    segment_request,
    split_lines,
    validate_selector,
)
from .services.dossier import build_dossier, dossier_filename, render_markdown
from .services.fixtures import NoFixture, ReplayTransport, load_transport
from .services.transcript import build_replay, segments_for as _segments_for

MAX_ANALYZE_CHARS = 16_000

# Explicit escapes keep the glyphs intact whatever encoding an editor or console assumes.
_DIRECTION_GLYPH = {"client": "\u2192", "server": "\u2190", "transport": "!"}
_GLYPH_CR = "\u240d"  # SYMBOL FOR CARRIAGE RETURN
_GLYPH_LF = "\u240a"  # SYMBOL FOR LINE FEED
_GLYPH_TAB = "\u21e5"  # RIGHTWARDS ARROW TO BAR


def wire(text: str) -> str:
    """Make the invisible bytes visible: CR, LF and TAB as glyphs.

    Rendered through Jinja autoescaping, so the payload is never trusted as HTML.
    """
    return (
        text.replace("\r\n", _GLYPH_CR + _GLYPH_LF)
        .replace("\n", _GLYPH_LF)
        .replace("\r", _GLYPH_CR)
        .replace("\t", _GLYPH_TAB)
    )


def _sample_for_landing(transport: ReplayTransport) -> dict[str, object]:
    """The one exchange the landing page explains. Read once at startup."""
    fixture = transport.fetch("gopher", 70, "")
    parsed = parse_response(fixture.response)

    steps = [
        {
            "direction": step.direction,
            "glyph": _DIRECTION_GLYPH.get(step.direction, "\u00b7"),
            "raw": step.raw,
            "note": step.note,
            "bytes": len(step.raw.encode("utf-8")),
            "is_terminator": step.raw == ".\r\n",
        }
        for step in fixture.steps
    ]
    notes = [
        {"key": f"{step.direction} {index:02d}", "note": step.note}
        for index, step in enumerate(fixture.steps, start=1)
        if step.note
    ][:4]

    return {
        "fixture_id": fixture.id,
        "host": fixture.host,
        "port": fixture.port,
        "selector_label": "(root)" if fixture.selector == "" else fixture.selector,
        "summary": parsed.summary,
        "steps": steps,
        "entries": [item.as_dict() for item in parsed.items],
        "notes": notes,
    }


class ReplayRequest(BaseModel):
    """Body for POST /api/replay. Defined at module level so FastAPI can resolve it."""

    host: str = Field(min_length=1, max_length=253)
    port: int = Field(ge=1, le=65535)
    selector: str = Field(default="", max_length=255)


class AnalyzeRequest(BaseModel):
    """Body for POST /api/analyze: a (possibly edited) response to run through the parser."""

    host: str = Field(min_length=1, max_length=253)
    port: int = Field(ge=1, le=65535)
    selector: str = Field(default="", max_length=255)
    response: str = Field(max_length=MAX_ANALYZE_CHARS)


def _load_audio(static_dir: Path) -> dict[str, list[str]]:
    """Pre-rendered narration, if the build has it. Missing file means TTS fallback."""
    path = static_dir / "audio" / "manifest.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return {key: value for key, value in data.items() if isinstance(value, list)}


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    transport = load_transport(settings.fixture_dir)

    app = FastAPI(
        title="Dead Protocol Hotline",
        version=settings.version,
        description="Replay a dead protocol and explain every byte of the exchange.",
    )
    app.state.settings = settings
    app.state.transport = transport
    engine = make_engine(settings)
    create_all(engine)
    app.state.engine = engine
    app.state.session_factory = make_session_factory(engine)

    @app.exception_handler(HotlineError)
    async def hotline_error(_: Request, exc: HotlineError):
        return JSONResponse(status_code=exc.status_code, content={"error": exc.as_dict()})

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_: Request, exc: RequestValidationError):
        first = exc.errors()[0] if exc.errors() else {}
        field = str(first.get("loc", [""])[-1]) if first.get("loc") else None
        error = {"code": "validation_failed", "message": first.get("msg", "Invalid request.")}
        if field:
            error["field"] = field
        return JSONResponse(status_code=422, content={"error": error})

    app.include_router(auth_api.router)
    app.include_router(items_api.router)

    templates = Jinja2Templates(directory=str(settings.templates_dir))
    templates.env.filters["wire"] = wire
    app.state.templates = templates

    sample = _sample_for_landing(transport)

    app.mount("/static", StaticFiles(directory=settings.static_dir), name="static")

    @app.get("/health")
    def health(request: Request) -> dict[str, object]:
        current: ReplayTransport = request.app.state.transport
        try:
            with request.app.state.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            database = "ok"
        except Exception:  # health must report, not raise
            database = "unreachable"
        return {
            "status": "ok",
            "version": settings.version,
            "mode": "replay-only",
            "database": database,
            "fixtures": {
                "count": len(current),
                "directory": str(settings.fixture_dir),
            },
        }

    @app.get("/")
    def landing(request: Request):
        return templates.TemplateResponse(
            name="landing.html",
            request=request,
            context={
                "fixture_count": len(transport),
                "sample": sample,
            },
        )

    @app.post("/api/replay")
    def replay(payload: ReplayRequest):
        """Replay a fixture and return an annotated transcript. Nothing is stored; see /api/items."""
        try:
            validate_selector(payload.selector)
        except BadSelector as exc:
            return JSONResponse(status_code=422, content={"error": exc.as_dict()})

        try:
            fixture = transport.fetch(payload.host, payload.port, payload.selector)
        except NoFixture as exc:
            return JSONResponse(
                status_code=404,
                content={"error": exc.as_dict(), "targets": transport.targets()},
            )

        return build_replay(fixture)

    @app.post("/api/analyze")
    def analyze(payload: AnalyzeRequest):
        """Run an edited response through the parser and report what the edit broke.

        Nothing is fetched. The fixture only supplies the unedited baseline.
        """
        try:
            validate_selector(payload.selector)
        except BadSelector as exc:
            return JSONResponse(status_code=422, content={"error": exc.as_dict()})
        try:
            fixture = transport.fetch(payload.host, payload.port, payload.selector)
        except NoFixture as exc:
            return JSONResponse(
                status_code=404,
                content={"error": exc.as_dict(), "targets": transport.targets()},
            )

        parsed = parse_response(payload.response)
        baseline = parse_response(fixture.response) if fixture.response else None
        baseline_issues = list(baseline.issues) if baseline else []
        introduced = [issue for issue in parsed.issues if issue not in baseline_issues]
        return {
            "fixture_id": fixture.id,
            "unchanged": payload.response == fixture.response,
            "summary": parsed.summary,
            "issues": list(parsed.issues),
            "baseline_issues": baseline_issues,
            "introduced_issues": introduced,
            "items": [item.as_dict() for item in parsed.items],
            "lines": [
                {"raw": line, "segments": [seg.as_dict() for seg in segment_line(line)]}
                for line in split_lines(payload.response)
            ],
        }

    @app.get("/api/dossier")
    def dossier(host: str, port: int, selector: str = "", format: str = "markdown"):
        """Download the annotated exchange for one fixture as Markdown or JSON."""
        if format not in ("markdown", "json"):
            return JSONResponse(
                status_code=422,
                content={
                    "error": {
                        "code": "bad_format",
                        "message": "format must be 'markdown' or 'json'.",
                        "field": "format",
                    }
                },
            )
        if not 1 <= port <= 65535:
            return JSONResponse(
                status_code=422,
                content={
                    "error": {
                        "code": "bad_port",
                        "message": "port must be between 1 and 65535.",
                        "field": "port",
                    }
                },
            )
        try:
            validate_selector(selector)
        except BadSelector as exc:
            return JSONResponse(status_code=422, content={"error": exc.as_dict()})
        try:
            fixture = transport.fetch(host, port, selector)
        except NoFixture as exc:
            return JSONResponse(
                status_code=404,
                content={"error": exc.as_dict(), "targets": transport.targets()},
            )

        data = build_dossier(fixture)
        name = dossier_filename(fixture, format)
        disposition = {"Content-Disposition": f'attachment; filename="{name}"'}
        if format == "json":
            return JSONResponse(content=data, headers=disposition)
        return Response(
            content=render_markdown(data),
            media_type="text/markdown; charset=utf-8",
            headers=disposition,
        )

    @app.get("/workspace")
    def workspace(request: Request):
        """The run flow in the browser. Saved sessions are available through /api/items."""
        return templates.TemplateResponse(
            name="workspace.html",
            request=request,
            context={
                "fixture_count": len(transport),
                "personas": PERSONAS,
                "targets": transport.targets(),
            },
        )

    @app.get("/intro")
    def intro(request: Request):
        """The cold open: four operators, the synthesized score and the recorded narration."""
        audio = _load_audio(settings.static_dir)
        personas = [
            {**persona, "audio": audio.get(persona["id"], [])}
            for persona in PERSONAS
        ]
        return templates.TemplateResponse(
            name="intro.html",
            request=request,
            context={"personas": personas},
        )

    return app


app = create_app()


if __name__ == "__main__":  # pragma: no cover
    import uvicorn

    uvicorn.run("hotline.main:app", reload=True, port=8000)
