---
inclusion: fileMatch
fileMatchPattern: "**/*.py"
---

# Structure steering

```
hotline/
  main.py            app factory, static/template mounts, health
  config.py          Settings (db path, fixture dir, demo credentials)
  db.py              engine, session factory, create_all
  models.py          User, HotlineSession, AuditEvent
  schemas.py         Pydantic request/response models
  deps.py            current-user resolution for demo sessions
  api/
    health.py  auth.py  items.py  settings.py
  services/
    hotlines.py      create/read/update + run orchestration, ownership
    audit.py         audit event writes
    fixtures.py      fixture loading + ReplayTransport
  protocol/
    gopher.py        request encoding, response parsing, annotation
    item_types.py    RFC 1436 item type -> name / MIME / category
  templates/         Jinja2: base, landing, workspace, detail, settings, partials
  static/            tokens.css, app.css, app.js, svg
  cli.py             Typer entrypoint
fixtures/gopher/     *.json exchanges (authored, labelled)
tests/               pytest: protocol unit tests, replay, API smoke
docs/                protocol-notes.md, demo-script.md
design/              standard copy, README (variant choice), tokens
```

## Rules

- A new protocol lives in its own module under `protocol/` and must not import from `api/`.
- Fixtures are data, not code. Never hardcode a payload inside a service.
- Templates receive plain dicts/Pydantic models. No SQLAlchemy sessions in templates.
- Any new endpoint gets a smoke test in the same change.
