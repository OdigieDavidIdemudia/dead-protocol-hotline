"""CLI entrypoint: the second surface on the same protocol core.

`fixtures` and `types` read the local catalogue. `run` calls the public HTTP API
(`POST /api/replay`) on a running hotline, so it needs `./run.ps1` in another
terminal. `sessions` and `show` read saved sessions through the same API, signing in as the demo user.
"""

from __future__ import annotations

import httpx
import typer
from rich.console import Console
from rich.table import Table

from .config import get_settings
from .protocol.item_types import table as item_type_table
from .services.fixtures import FixtureError, load_transport

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Dead Protocol Hotline: replay Gopher and explain every byte.",
)
console = Console()


@app.callback()
def main() -> None:
    """Dead Protocol Hotline."""


@app.command("fixtures")
def list_fixtures() -> None:
    """List every authored fixture this build can dial."""
    settings = get_settings()
    try:
        transport = load_transport(settings.fixture_dir)
    except FixtureError as exc:
        console.print(f"[red]Fixture error:[/red] {exc}")
        raise typer.Exit(code=1) from exc

    table = Table(title="Gopher fixtures", show_lines=False)
    table.add_column("id", style="cyan", no_wrap=True)
    table.add_column("target", style="white")
    table.add_column("selector", style="dim")
    table.add_column("outcome")
    table.add_column("source", style="dim")

    for fixture in sorted(transport.fixtures, key=lambda f: f.id):
        outcome = fixture.outcome if fixture.outcome == "ok" else f"[yellow]{fixture.outcome}[/yellow]"
        if fixture.selector:
            selector = fixture.selector
        elif fixture.selector_prefix:
            selector = f"{fixture.selector_prefix}\u2026"
        else:
            selector = "(root)"
        table.add_row(
            fixture.id,
            f"{fixture.host}:{fixture.port}",
            selector,
            outcome,
            fixture.source,
        )
    console.print(table)
    console.print(
        f"[dim]{len(transport)} exchanges, replayed only. No network calls.[/dim]"
    )


@app.command("types")
def list_types() -> None:
    """Print the RFC 1436 item-type table the transcript decodes against."""
    table = Table(title="Gopher item types")
    table.add_column("char", style="cyan", no_wrap=True)
    table.add_column("name")
    table.add_column("scope", style="dim")
    table.add_column("category")
    table.add_column("mime", style="dim")
    for item in item_type_table():
        table.add_row(item.char, item.name, item.standard, item.category, item.mime)
    console.print(table)



DEFAULT_URL = "http://127.0.0.1:8000"


def fetch_replay(client, host: str, port: int, selector: str) -> tuple[int, dict]:
    """POST one dial to /api/replay with any httpx-compatible client. Returns (status, body)."""
    response = client.post(
        "/api/replay", json={"host": host, "port": port, "selector": selector}
    )
    return response.status_code, response.json()


@app.command("run")
def run_exchange(
    host: str = typer.Argument("gopher", help="Fixture host to dial."),
    selector: str = typer.Argument("", help="Selector to send (empty is the root menu)."),
    port: int = typer.Option(70, "--port", "-p"),
    url: str = typer.Option(DEFAULT_URL, "--url", help="Base URL of a running hotline."),
) -> None:
    """Dial a recorded fixture through the API and print the exchange step by step."""
    try:
        with httpx.Client(base_url=url, timeout=10.0) as client:
            status, body = fetch_replay(client, host, port, selector)
    except httpx.HTTPError as exc:
        console.print(f"[red]Cannot reach the hotline at {url}:[/red] {exc}")
        console.print("[dim]Start it with ./run.ps1 and try again.[/dim]")
        raise typer.Exit(code=1) from exc

    if status != 200:
        error = body.get("error") if isinstance(body, dict) else None
        if isinstance(error, dict):
            console.print(f"[red]{error.get('code', status)}:[/red] {error.get('message', body)}", markup=True)
        else:
            console.print(f"[red]HTTP {status}:[/red] that server did not answer like the hotline.")
        raise typer.Exit(code=1)

    fixture = body["fixture"]
    console.print(
        f"[bold]{fixture['label']}[/bold] [dim]({fixture['source']}, {fixture['outcome']})[/dim]"
    )
    console.print(f"[dim]{fixture['provenance']}[/dim]")
    for step in body["steps"]:
        arrow = "->" if step["direction"] == "client" else "<-"
        console.print(
            f"{arrow} [cyan]{step['direction']}[/cyan] {step['bytes']} bytes: {step['note']}"
        )
        console.print(f"   {step['raw']!r}", markup=False, highlight=False)


def demo_headers(client) -> dict[str, str]:
    """Sign in as the seeded demo user and return a bearer header."""
    token = client.post("/api/auth/demo").json()["token"]
    return {"Authorization": f"Bearer {token}"}


def _connect(url: str):
    return httpx.Client(base_url=url, timeout=10.0)


def _unreachable(url: str, exc: Exception) -> typer.Exit:
    console.print(f"[red]Cannot reach the hotline at {url}:[/red] {exc}")
    console.print("[dim]Start it with ./run.ps1 and try again.[/dim]")
    return typer.Exit(code=1)


@app.command("sessions")
def list_sessions(
    url: str = typer.Option(DEFAULT_URL, "--url", help="Base URL of a running hotline."),
) -> None:
    """List the demo user's saved sessions, newest first."""
    try:
        with _connect(url) as client:
            items = client.get("/api/items", headers=demo_headers(client)).json()["items"]
    except httpx.HTTPError as exc:
        raise _unreachable(url, exc) from exc
    table = Table(title="Saved sessions")
    for column in ("id", "title", "target", "status"):
        table.add_column(column)
    for item in items:
        target = item["target"]
        table.add_row(
            str(item["id"]),
            item["title"],
            f"{target['host']}:{target['port']} {target['selector'] or '(root)'}",
            item["status"],
        )
    console.print(table)


@app.command("show")
def show_session(
    item_id: int = typer.Argument(..., help="Session id from `sessions`."),
    url: str = typer.Option(DEFAULT_URL, "--url", help="Base URL of a running hotline."),
) -> None:
    """Print one saved session and its stored transcript."""
    try:
        with _connect(url) as client:
            response = client.get(f"/api/items/{item_id}", headers=demo_headers(client))
    except httpx.HTTPError as exc:
        raise _unreachable(url, exc) from exc
    body = response.json()
    if response.status_code != 200:
        error = body.get("error", {})
        console.print(f"[red]{error.get('code', response.status_code)}:[/red] {error.get('message', '')}")
        raise typer.Exit(code=1)
    console.print(f"[bold]{body['title']}[/bold] [dim]({body['status']})[/dim]")
    transcript = body.get("transcript")
    if not transcript:
        console.print("[dim]Not run yet. POST /api/items/{id}/run to record a transcript.[/dim]")
        return
    for step in transcript.get("steps", []):
        arrow = "->" if step["direction"] == "client" else "<-"
        console.print(f"{arrow} {step['direction']} {step['bytes']} bytes: {step['note']}", markup=False)
        console.print(f"   {step['raw']!r}", markup=False, highlight=False)

if __name__ == "__main__":  # pragma: no cover
    app()
