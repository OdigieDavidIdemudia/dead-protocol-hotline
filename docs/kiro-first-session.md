# First Kiro session — playbook

Kiro is installed (1.4.236). This is the exact sequence for the first session, so the work produces
reviewable evidence instead of a vague "I used Kiro" claim.

## 0. Before you open Kiro

```powershell
# Repo is already a git repo with three commits.
git status          # should be clean
python -m pytest    # 44 passing
```

Open **Kiro**, sign in, then **File → Open Folder** → this directory.
Accept the workspace trust prompt. Trust is required for `.kiro/agents/` to load.

## 1. Confirm the artifacts loaded

- Kiro panel → **Steering**: `product.md`, `tech.md`, `structure.md`.
- Kiro panel → **Specs**: `dead-protocol-hotline`.
- Kiro panel → **Agent Hooks**: the three hooks, enabled.
- Kiro panel → **MCP Servers**: `playwright`, `context7` (start with `npx`, so Node must be on PATH).

If a server fails to connect, open the Kiro MCP logs and note it. A failed MCP is worth documenting,
not hiding.

## 2. Prove a hook fires (2 minutes, real evidence)

Ask in chat:

> Edit `hotline/config.py` and add a comment line at the end of the file.

The `PostFileSave` hook should run `python -m pytest -q -x` and show the output.

**Capture:** screenshot of the hook output in the Kiro panel. Save to `docs/evidence/01-hook-fired.png`.

## 3. First spec task

Paste this, unedited:

> Read `.kiro/steering/`, then `.kiro/specs/dead-protocol-hotline/requirements.md` and
> `design.md`. Implement only task 1 from `tasks.md`: SQLite models, `db.py`, `schemas.py`,
> `deps.py`, and the item API (`/api/auth/demo`, `/api/items` CRUD, `/api/items/{id}/run`) wired
> through a `services/hotlines.py` that uses the existing `ReplayTransport` and `parse_response`.
> Do not build UI. Do not add network code. Add smoke tests for auth, ownership and run persistence.
> Follow `tech.md` exactly.

Then review the diff. If it drifts, steer it with a specific correction and note what you had to say
— that is material for the write-up.

**Commit after the task passes**, and log the session in `KIRO_USAGE.md`.

## 4. Run the verifier agent

Switch to the `protocol-verifier` agent and ask:

> Verify the current working tree against RFC 1436 and the fixture honesty rules.

Expect a "clean" or a list of violations with file and line. Save the transcript.

## 5. Browser evidence via MCP

Ask:

> Using the Playwright MCP server, open http://127.0.0.1:8000, click "Play exchange", wait for the
> status line to say Complete, and save a screenshot to `docs/evidence/02-run.png`.

This is the first half of the demo video's visual evidence, captured by Kiro itself.

## 6. What to write down as you go

After each session, append to the log in `KIRO_USAGE.md`:

| Field | Example |
| --- | --- |
| Surface | IDE / CLI |
| Task | "Task 1: item API" |
| What worked | Hook caught a bad fixture; steering prevented a socket |
| What failed | MCP server needed Node on PATH |
| Artifact | commit hash, `docs/evidence/02-run.png` |

## 7. Credits

Kiro panel → account menu → copy your **Kiro user ID**, then submit the credit request form
(deadline **Dec 1, 12:00 PM PT**). The form asks for the ID and project details; getting it wrong
means no credits.

## Rules for the write-up

1. No claim without an artifact, a commit, or a screenshot.
2. State the pre-Kiro work plainly (it is already disclosed in `KIRO_USAGE.md`).
3. Report failures as well as wins. Judges ask for "next-level understanding", and knowing where a
   tool breaks is evidence of that.
