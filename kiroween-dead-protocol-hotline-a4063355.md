# Dead Protocol Hotline — Build Specification

> A Kiro-built bridge that lets a modern web app talk to a dead protocol before it disappears.

Generated 2026-11-17T16:42:56.237843Z from the BugX Idea Lab.

## 1. Problem
Useful protocols and tools die because their clients disappear, taking institutional knowledge with them.

## 2. Solution
Build a modern Kiro app that revives one dead protocol (Gopher, Finger, IRC or Usenet) behind a safe web or CLI interface with an explainable history view. Build it for using Kiro.

## 3. Why now
Kiro specs make it practical to reconstruct a protocol, write tests and document the revival in one build.

## 4. MVP scope
One protocol, one read-only use case, a modern client, fixtures and a short technical write-up. No live third-party data. Uses using Kiro.

## 5. Stack
| Layer | Choice |
| --- | --- |
| Frontend | Python 3.12 CLI |
| Backend | Python 3.12 + FastAPI |
| Database | SQLite + SQLAlchemy (Postgres for production) |
| Package manager | uv |
| Kiro workflow | Kiro IDE/CLI + specs, hooks, steering and Kiro Crew |
| Deployment | Kiro-built app deployed to a public URL; repo includes .kiro artifacts |

**Why this stack:** Chosen as the fastest path for an AI/data-heavy product with a small team. The UI stays on the user's React stack where possible.

## 6. Requirements
### Functional
- Deliver the core flow: Build a modern Kiro app that revives one dead protocol (Gopher, Finger, IRC or Usenet) behind a safe web or CLI interface with an explainable history view. Build it for using Kiro.
- Implement the MVP scope: One protocol, one read-only use case, a modern client, fixtures and a short technical write-up. No live third-party data. Uses using Kiro.
- Provide seeded demo data so the experience works without external services.
- Expose a health endpoint and a clear error state for failed operations.
- Include a short in-product explanation of what the product does and who it is for.

### Non-functional
- A new user can complete the core flow in under 3 minutes.
- The demo works locally with one command and no paid third-party dependency.
- All user input is validated server-side and rendered safely.
- Core logic has at least smoke tests; the demo path has a deterministic fixture.
- Address the judging criteria: State the problem, show the working core flow, and end on the measurable outcome. Explicitly demo impact, innovation, demo.
- Commit the .kiro directory at the repository root (do not gitignore it).
- Use Kiro specs, hooks, steering or Kiro Crew and record the evidence in the README.

### Out of scope
- Production billing, complex admin permissions and enterprise SSO.
- Native app store publishing, unless the brief explicitly requires it.
- Any private dataset, unavailable API or research breakthrough.
- Features that cannot be shown in the 3-minute demo.

## 7. User flows
1. A first-time user lands, understands the problem and starts the seeded demo.
2. The user creates or opens a core record and runs the primary action.
3. The user sees a result with a clear before/after or measurable outcome.
4. The user can recover from an error without losing the demo path.

## 8. Data model
### User
`id`, `email`, `display_name`, `created_at`

### DeadProtocolHotline
`id`, `owner_id`, `title`, `status`, `payload (JSON)`, `created_at`, `updated_at`

### AuditEvent
`id`, `actor_id`, `action`, `object_type`, `object_id`, `created_at`

## 9. API
| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Liveness and readiness for the demo. |
| POST | `/api/auth/demo` | Create or resume a seeded demo user. |
| GET | `/api/items` | List the current user's core records. |
| POST | `/api/items` | Create a core record with validation. |
| GET | `/api/items/{id}` | Read one record; enforce ownership. |
| PATCH | `/api/items/{id}` | Update an owned record. |
| POST | `/api/items/{id}/run` | Run the product's core action and return a result. |

## 10. UI routes
| Route | Screen | Purpose |
| --- | --- | --- |
| `/` | Landing | Explain the problem and start the demo. |
| `/app` | Workspace | Main product flow with seeded data. |
| `/app/items/:id` | Item detail | Show one record and the core action result. |
| `/settings` | Settings | Demo user, theme and reset-data action. |

## 11. Build plan
- [ ] **Day 1** — Spec the protocol and fixture the exchange → Readable protocol notes and fixtures
- [ ] **Day 2** — Kiro-driven client and safe UI → End-to-end read path
- [ ] **Day 3** — Tests, Kiro write-up and demo → Revival demo and submission notes

## 12. Demo script
1. Show a dead protocol exchange, open the modern Kiro client, then query it through the new interface

## 13. Acceptance criteria
- [ ] The app starts locally with one documented command.
- [ ] The seeded demo user can complete the core flow end to end.
- [ ] The primary action returns a visible result and persists after refresh.
- [ ] Ownership/access checks are enforced on the server, not only in the UI.
- [ ] The README includes setup, demo credentials and a 3-minute script.
- [ ] At least one smoke test covers the core action.
- [ ] The final demo runs without a paid third-party dependency.
- [ ] The public GitHub repository contains the .kiro directory and an open-source license.
- [ ] The submission explains how Kiro IDE/CLI/Web/Crew, specs, hooks or steering were used.
- [ ] The demo video is under three minutes and shows the working app.

## 14. Risks
- Protocol ambiguity and scope creep
- Keep one read-only use case

## 15. Judging alignment
State the problem, show the working core flow, and end on the measurable outcome. Explicitly demo impact, innovation, demo.

## 16. Implementation prompt
```text
Build the following hackathon project from this specification.

Project: Dead Protocol Hotline
One-liner: A Kiro-built bridge that lets a modern web app talk to a dead protocol before it disappears.
Problem: Useful protocols and tools die because their clients disappear, taking institutional knowledge with them.
Solution: Build a modern Kiro app that revives one dead protocol (Gopher, Finger, IRC or Usenet) behind a safe web or CLI interface with an explainable history view. Build it for using Kiro.

STACK — do not substitute unless explicitly approved:
- Frontend: Python 3.12 CLI
- Backend: Python 3.12 + FastAPI
- Database: SQLite + SQLAlchemy (Postgres for production)
- Package manager: uv
- Deployment: Kiro-built app deployed to a public URL; repo includes .kiro artifacts
- Kiro workflow: Kiro IDE/CLI + specs, hooks, steering and Kiro Crew

Implement only the MVP:
One protocol, one read-only use case, a modern client, fixtures and a short technical write-up. No live third-party data. Uses using Kiro.

Required API:
[
  {
    "method": "GET",
    "path": "/health",
    "purpose": "Liveness and readiness for the demo."
  },
  {
    "method": "POST",
    "path": "/api/auth/demo",
    "purpose": "Create or resume a seeded demo user."
  },
  {
    "method": "GET",
    "path": "/api/items",
    "purpose": "List the current user's core records."
  },
  {
    "method": "POST",
    "path": "/api/items",
    "purpose": "Create a core record with validation."
  },
  {
    "method": "GET",
    "path": "/api/items/{id}",
    "purpose": "Read one record; enforce ownership."
  },
  {
    "method": "PATCH",
    "path": "/api/items/{id}",
    "purpose": "Update an owned record."
  },
  {
    "method": "POST",
    "path": "/api/items/{id}/run",
    "purpose": "Run the product's core action and return a result."
  }
]

Data model:
{
  "entities": [
    {
      "name": "User",
      "fields": [
        "id",
        "email",
        "display_name",
        "created_at"
      ]
    },
    {
      "name": "DeadProtocolHotline",
      "fields": [
        "id",
        "owner_id",
        "title",
        "status",
        "payload (JSON)",
        "created_at",
        "updated_at"
      ]
    },
    {
      "name": "AuditEvent",
      "fields": [
        "id",
        "actor_id",
        "action",
        "object_type",
        "object_id",
        "created_at"
      ]
    }
  ],
  "notes": "Adapt names and fields to the idea. Keep the demo model small and explicit."
}

Build plan:
[
  {
    "day": 1,
    "focus": "Spec the protocol and fixture the exchange",
    "output": "Readable protocol notes and fixtures"
  },
  {
    "day": 2,
    "focus": "Kiro-driven client and safe UI",
    "output": "End-to-end read path"
  },
  {
    "day": 3,
    "focus": "Tests, Kiro write-up and demo",
    "output": "Revival demo and submission notes"
  }
]

Acceptance criteria:
[
  "The app starts locally with one documented command.",
  "The seeded demo user can complete the core flow end to end.",
  "The primary action returns a visible result and persists after refresh.",
  "Ownership/access checks are enforced on the server, not only in the UI.",
  "The README includes setup, demo credentials and a 3-minute script.",
  "At least one smoke test covers the core action.",
  "The final demo runs without a paid third-party dependency.",
  "The public GitHub repository contains the .kiro directory and an open-source license.",
  "The submission explains how Kiro IDE/CLI/Web/Crew, specs, hooks or steering were used.",
  "The demo video is under three minutes and shows the working app."
]

Constraints:
- No private data, unavailable APIs or research breakthroughs.
- Seed deterministic demo data.
- Validate and authorize on the server.
- Include loading, empty, error and success states.
- Finish with a README and a 3-minute demo script.

```
