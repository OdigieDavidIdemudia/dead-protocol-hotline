# Requirements — Dead Protocol Hotline (Gopher revival)

Naming note: the spec's `DeadProtocolHotline` entity is implemented as `HotlineSession` with the same
fields. `items` in the API paths means "hotline sessions".

## R1 — Landing and framing

1. WHEN a visitor opens `/` THE system SHALL explain, in one screen, what a dead protocol is, why
   clients matter, and what this app demonstrates.
2. WHEN a visitor opens `/` THE system SHALL offer a single primary action that starts the demo.
3. THE system SHALL state in-product that all exchanges are replayed from fixtures and that no
   third-party server is contacted.

## R2 — Demo identity

1. WHEN a client posts to `/api/auth/demo` THE system SHALL create or resume exactly one seeded demo
   user and return a session token plus the user.
2. WHEN a request to `/api/items*` arrives without a valid session token THE system SHALL respond
   `401` and SHALL NOT mutate data.
3. THE system SHALL NOT require email, password or any third-party sign-in for the demo path.

## R3 — Core record (HotlineSession)

1. WHEN a client posts a valid item THE system SHALL persist it with `status = "draft"`, an owner of
   the current user, and `created_at`/`updated_at`.
2. WHEN a client posts an item whose `selector` is empty, longer than 255 characters, or contains
   CR/LF THE system SHALL respond `422` with a field-level message.
3. WHEN a client requests an item owned by another user THE system SHALL respond `404`.
4. WHEN a client patches an owned item THE system SHALL allow only `title`, `selector`, `host`,
   `port`, `notes` and SHALL reject unknown fields.

## R4 — Core action (run)

1. WHEN a client posts `/api/items/{id}/run` THE system SHALL resolve the fixture for the item's
   `(host, port, selector)`, parse the response, persist the resulting transcript in the item's
   `payload`, set `status` to `ok` or `error`, and return the transcript.
2. WHEN no fixture matches THE system SHALL set `status = "error"` with code `no_fixture` and SHALL
   still return `200` with a structured error transcript, so the demo path never dead-ends.
3. WHEN a fixture defines a transport failure (timeout, refused, malformed) THE system SHALL render
   it as a transcript step, not an unhandled exception.
4. THE system SHALL make a run idempotent: running the same item twice yields byte-identical output.
5. THE system SHALL record an `AuditEvent` for every create, update and run.

## R5 — Explainable transcript

1. WHEN a transcript is returned THE system SHALL include, per step: direction, raw text, byte count,
   and a human-readable `note`.
2. WHEN the response is a Gopher menu THE system SHALL decode every line into
   `type, display, selector, host, port` and SHALL classify each item type as text, menu, search,
   binary or info.
3. WHEN the response terminates THE system SHALL mark the terminator (`.\r\n`) and explain that it
   ends the item, not the connection.
4. THE system SHALL surface protocol-level errors with a code a client can switch on.

## R6 — Workspace and detail views

1. WHEN `GET /app` is opened THE system SHALL list the demo user's sessions with title, target,
   status and last run time, and SHALL show empty, loading and error states.
2. WHEN `GET /app/items/{id}` is opened THE system SHALL show the target, the raw transcript and the
   decoded menu table side by side, plus the audit trail.
3. WHEN a run fails THE system SHALL show a recoverable error with a retry that does not lose input.

## R7 — CLI parity

1. WHEN the user runs `hotline run --selector <s> --host <h>` THE CLI SHALL perform the same core
   action through the public API and print the annotated transcript.
2. WHEN the API is unreachable THE CLI SHALL exit non-zero with a clear message, not a traceback.
3. THE CLI SHALL provide `hotline sessions`, `hotline run`, `hotline show <id>` and `hotline fixtures`.

## R8 — Settings

1. WHEN `/settings` is opened THE system SHALL show the demo user, theme preference and a reset
   action.
2. WHEN reset is confirmed THE system SHALL delete the demo user's sessions and reseed the baseline
   sessions, and SHALL require a POST (not a GET).

## R9 — Non-functional

1. THE app SHALL start with one documented command and no paid third-party service.
2. THE app SHALL render all user-supplied text escaped; no `|safe` on user content.
3. THE app SHALL meet WCAG AA contrast in both light and dark modes and SHALL honour
   `prefers-reduced-motion`.
4. THE app SHALL include smoke tests for the protocol parser, the replay transport and `POST /run`.

## R10 — Submission artifacts

1. THE repository SHALL commit `.kiro/` with steering, a spec and at least two hooks.
2. THE repository SHALL include an MIT license, a README with setup, demo credentials and a
   three-minute script, and a short technical write-up of the protocol.
3. THE README SHALL describe how Kiro was actually used — no claims beyond what was done.
