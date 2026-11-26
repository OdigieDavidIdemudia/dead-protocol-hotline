# Kiro evidence capture — one page

The verifier is done. This is the remaining IDE capture list. Work top to bottom; after each item,
update `KIRO_USAGE.md` §10 and §11 and commit. If a surface fails, record the failure — do not fake a
screenshot.

**Already captured:** `docs/evidence/02-verifier-agent.txt` — the `protocol-verifier` transcript,
final run clean after the fixes in the current tree.

---

## 0. Setup (5 minutes)

- [ ] Open the repository folder in **Kiro IDE**.
- [ ] Accept the workspace trust prompt. Without trust, `.kiro/agents` and hooks do not load.
- [ ] Open the Kiro panel → **Steering**: `product.md`, `tech.md`, `structure.md`.
- [ ] **Specs**: `dead-protocol-hotline`.
- [ ] **Agent Hooks**: the three hooks, enabled.
- [ ] **MCP Servers**: `playwright` and `context7` (start with `npx`; Node must be on PATH).
- [ ] If a server fails to connect, open the MCP logs and note it. A failed MCP is evidence too.

---

## 1. Hook fired — `01-hook-fired.png`

**What it proves:** `PostFileSave` runs the test suite on a Python edit.

1. In Kiro chat, ask:

   > Edit `hotline/config.py` and add a comment line at the end of the file.

2. The hook should run `python -m pytest -q -x`.
3. Screenshot the Kiro panel showing the hook name and the pytest output.
4. Save as `docs/evidence/01-hook-fired.png`.

If it does not fire:

- Check the hook is enabled and the workspace is trusted.
- Check the Kiro output panel for the hook log.
- Record “configured but did not fire in this session” in the ledger. Do not claim otherwise.

---

## 2. Playwright MCP — `03-playwright-run.png`

**What it proves:** MCP can drive the real app and capture the run.

1. In Kiro, use the **playwright** MCP server.
2. Ask it to open `http://127.0.0.1:8000/` (or the deployed URL), pick **The Night Operator**, and
   run the mission to `/about`.
3. Screenshot the browser and the MCP tool call in the Kiro panel.
4. Save as `docs/evidence/03-playwright-run.png`.
5. Note one thing MCP made possible that would have been manual.

If the local server is not running:

```powershell
./run.ps1
```

---

## 3. Spec Review — `04-spec-review.png`

**What it proves:** the Kiro Review flow changed or confirmed a requirement/design decision.

1. Open `.kiro/specs/dead-protocol-hotline/requirements.md` and `design.md` in Kiro.
2. Start **Review** on the requirements or design.
3. Accept one concrete change, or reject one with a reason.
4. Screenshot the review comment and the resulting edit.
5. Save as `docs/evidence/04-spec-review.png`.
6. Add a one-line note to `KIRO_USAGE.md` §3: what changed and why.

If no change is needed, record “reviewed, no change” with the screenshot. That is still evidence.

---

## 4. Correctness — `05-correctness.png`

**What it proves:** Kiro Correctness was run on the parser requirements and compared with Hypothesis.

The Hypothesis suite is already in the repo:

```powershell
.venv\Scripts\python.exe -m pytest tests/properties -q
```

1. Run the command above and keep the output.
2. In Kiro, run **Correctness** on the parser requirements (R1–R3 or the parser section).
3. Screenshot the Correctness result and the Hypothesis run.
4. Save as `docs/evidence/05-correctness.png`.
5. Record whether Correctness found anything Hypothesis did not.

Properties already covered:

- `parse_response` never raises on arbitrary text.
- Text encode → parse round-trips every line.
- Dot-stuffing inverts.
- A real period line terminates.
- `segment_line` covers a line exactly once with contiguous offsets.

---

## 5. After each capture

- [ ] Add the date, surface, task and screenshot to `KIRO_USAGE.md` §10.
- [ ] Change the row in §11 from **Pending** to **Captured**.
- [ ] Mention one thing that worked and one thing that did not.
- [ ] Commit and push.

```powershell
git add docs/evidence KIRO_USAGE.md
git -c user.name="Idemudia" -c user.email="odigiepeters@gmail.com" commit -m "Capture Kiro evidence: <item>"
git push
```

---

## Definition of done

- [ ] `01-hook-fired.png` shows a real hook run.
- [ ] `02-verifier-agent.txt` is the clean transcript (already present).
- [ ] `03-playwright-run.png` shows MCP driving the mission.
- [ ] `04-spec-review.png` shows a Review decision.
- [ ] `05-correctness.png` shows Correctness against the Hypothesis suite.
- [ ] `KIRO_USAGE.md` §11 has no row claiming “captured” without the file.
- [ ] No screenshot is staged, cropped, or described in a way it does not support.

If only the verifier and the hook land, say that. The ledger is more valuable honest than complete.
