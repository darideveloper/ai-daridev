# Examples and exercises

Audience: a developer or team practising the workflow before using it on real work.
Last verified: 2026-12-19

Each exercise states the goal, the setup, the commands, the expected output and the verification.
Do them in order; Exercise 1 is the one that proves the install.

## Exercise 0 — Verify the install (5 min)

**Goal:** prove the installer links the skills and creates the global block.

**Setup:** a disposable `HOME`, so your real agent config is untouched.

```bash
tmp="$(mktemp -d)"
HOME="$tmp" ./scripts/install.sh
HOME="$tmp" ./scripts/install.sh --check
test -f "$tmp/.config/opencode/AGENTS.md"
grep -q 'daridev' "$tmp/.config/opencode/AGENTS.md"
```

**Expected:** `--check` prints `ok` for each skill, each command and the block; no `MISS`, no
`STALE`.

**Verify:** the `test` and `grep` exit `0`.

**Common failure:** `--check` reports a stale block — re-run the installer in the same `HOME`.

## Exercise 1 — A light task, no Odoo (15 min)

**Goal:** run plan → pair → archive without a card.

**Setup:**

```bash
mkdir -p /tmp/daridev-lab
cd /tmp/daridev-lab
git init
printf '<!-- daridev:start -->\n<!-- daridev:end -->\n' > AGENTS.md
git add AGENTS.md
git -c user.name=lab -c user.email=lab@example.com commit -qm "chore: init"
git checkout -qb lab
```

**Steps:** open the agent in `/tmp/daridev-lab` and run:

```text
/daridev-plan "add a /health endpoint that returns ok"
```

Approve the plan, then:

```text
/daridev-pair step stage
```

Choose **current branch** at the worktree question; `step stage` answers the pace, so there is no
second question. Finish with:

```text
/daridev-archive
```

**Expected:** `Odoo: off · chat-only`; a brief with `Problem`, `Done when` and 3–7 steps; one gate;
after each yes the first line reads `staged: N files`; the close commits the index and the archive
asks twice before writing the log (confirm both) — choose **Commit, no push** at each offer, the lab has no remote;
`docs/records/spec.md` and `docs/records/log.md` written; no card.

**Verify:**

```bash
test -f /tmp/daridev-lab/docs/records/spec.md
test -f /tmp/daridev-lab/docs/records/log.md
test "$(git -C /tmp/daridev-lab rev-list --count HEAD)" -ge 2
```

**Common failure:** `pair` asks the worktree question and you answer **worktree** — the exercise
then works in a sibling folder; remove it after the run or choose current branch next time.

## Exercise 2a — A carded task, skip review (20 min)

**Goal:** run the carded path without a review pass.

**Setup:** an Odoo project with the backlog, `Sprint Backlog`, `In Progress` and validated stages,
and the `agent` and `next:you` tags. In the repo’s `AGENTS.md`, set:

```md
<!-- daridev:start -->
- odoo_project: <project>
- odoo_stage_done: <validated stage>
- card_tag: <tag>
<!-- daridev:end -->
```

Create a card in Backlog.

**Steps:**

```text
/daridev-plan #<id>
/daridev-pair
/daridev-archive #<id>
```

Approve the plan, run the steps, then pick **Archive skipping review** at archive and confirm both
archive questions.

**Expected:** the card moves to `Sprint Backlog`, then `In Progress`; the subtasks mirror the
steps; `pair` sets the green dot at its close; `archive` moves the card to the validated column and
`1_done` with `date_end`, **without** the green dot.

**Verify:** the card is in the validated column, the subtasks are `1_done`, `date_end` is stamped,
and `docs/records/log.md` has a 4-line entry.

**Common failure:** the skill says the project has 0 or 2 matches — make `odoo_project` exact.

## Exercise 2b — Odoo off, audit a pasted plan (10 min)

**Goal:** practise the check mode and pair without a card.

**Setup:** paste a brief into the chat with `Problem`, `Done when` and 3–7 steps.

**Steps:**

```text
/daridev-plan check
```

Fix the findings, approve the plan, then:

```text
/daridev-pair
/daridev-archive
```

**Expected:** `check` reads the plan and the named files, writes nothing, reports the state and
lists its changes;
`pair` consumes the approved plan from the conversation; `archive` writes the spec and log; no card
is created.

**Verify:** no card exists in Odoo; `docs/records/spec.md` and `log.md` are present.

**Common failure:** treating the pasted block as a card plan — a pasted block is a standalone check.

## Exercise 3 — The full flow with review (45 min)

**Goal:** run plan → pair → review → archive with a real review pass.

**Setup:** the Odoo board from Exercise 2a. Use a second developer account, or accept
`self-reviewed` in the Review block.

**Steps:**

```text
/daridev-plan #<id>
/daridev-pair
/daridev-review #<id>
/daridev-archive #<id>
```

At the review surface question choose **local**; the block records
`surface: local — prod unproven`.

**Expected:** `pair` sets the green dot; `review` probes every `Done when`, writes one
`Review` block, flips the passing steps and moves the card to the validated column;
`archive` closes it as `1_done` with `date_end`.

**Verify:** the card is validated, the Review block names the surface, the green dot is present,
and `log.md` has the entry.

**Common failure:** a `Done when` that cannot be proven is a FAIL; fix the step and re-run review.

## Exercise 4 — A failing review and the fix (30 min)

**Goal:** see the yellow path.

**Setup:** a card whose `Done when` is deliberately false (for example, the endpoint returns 500).

**Steps:**

```text
/daridev-review #<id>
```

Fix the code, then run review again, then archive.

**Expected:** the first review writes `state=02_changes_requested`, moves the card to In Progress,
turns the failing steps yellow and keeps `next:you` consistent with the next open step. The second
review passes and moves the card to the validated column.

**Verify:** the first Review block is replaced, the failing step is `02_changes_requested` before the
fix and `1_done` after it, and the card ends validated.

**Common failure:** the card has an open step, so review refuses the green dot — close or cancel the
step first.

## Exercise 5 — The no-MCP teammate (20 min)

**Goal:** run a card without editing Odoo.

**Setup:** a card planned by someone with MCP; copy its description.

**Steps:** paste the card text and run:

```text
/daridev-pair
/daridev-archive --no-odoo
```

Use the slug or the pasted brief when archive asks; `--no-odoo` keeps it off the board.

For a visual step, follow the printed upload block: the screenshot is under
`/tmp/opencode/daridev-evidence/<date>-<slug>/pN-<step>.png` (temp outside the repo, same
machine); open the card and paste the label and image
under `Evidence`, or send the files to the reviewer.

**Expected:** the code and the temp evidence exist; the card is not edited by the teammate.

**Verify:** every visual label matches a step in `Steps` and the temp file exists on this
machine; a waived visual step shows its `waived:` line instead of an image.

**Common failure:** the path points into the repo — off-mode screenshots use temp outside the
repo, and on-mode they live only in the card gallery.

## Exercise 6 — Campaign dry run (15 min)

**Goal:** read the campaign gate without writing anything.

**Setup:** an Odoo project in the block (`odoo_project`) and a card in the in-progress column.

**Steps:**

```text
/daridev-campaign --dry-run cards:#<id>
```

**Expected:** the pre-flight questions, the batch, the gate and every write are printed; no branch,
worktree, journal or Odoo write is created.

**Verify:** `git worktree list` is unchanged and `/tmp/opencode/campaign/` has no new journal.

**Common failure:** a marker-only block has no `odoo_project`; campaign stops in one line.

## Quiz

Answer before opening the details. Six questions.

1. What is a card?
2. What does the green dot mean, and how is it different from the validated column?
3. When is Odoo on for a session?
4. What are the two gates?
5. What is a `[you]` step?
6. Where does evidence live?

<details>
<summary>Answers</summary>

1. The Odoo task that carries the plan, the subtasks and the evidence. Optional; a light run has no
   card.
2. The green dot is `state=03_approved`, set by `pair` at its close, with the stage untouched. The
   validated column is the `odoo_stage_done` stage, reached only by `review` (or by an explicit
   skip-review close, without the dot). The column proves someone else looked.
3. When the session says `--odoo`, names a card, or you say so. A one-liner is off; `plan` with
   nothing asks once, default no.
4. The plan and the close. `step` pace adds one per step.
5. A step only you can do; the agent hands it over and never implements it without `do it`.
6. On-mode: only in the card’s `Evidence` gallery (temp staging under
   `/tmp/opencode/daridev-evidence/` is discarded at `pair` Close). Off-mode: that temp folder
   outside the repo, validated locally on the same machine.

</details>

## Sample transcript

A light run, abbreviated:

```text
/daridev-plan "add a /health endpoint that returns ok"
Odoo: off · chat-only
## Plan: add a health endpoint
_standalone · no card_

**Problem:** the app has no health endpoint.
**Done when:**
- `GET /health` returns 200 and `{"ok": true}`.
**Out of scope:** authentication.
**Touched:** `app/routes.py`, `tests/test_health.py`.

- ☐ p1 Add the health route — [agent]
  - ☐ `tests/test_health.py` — the test fails before the route exists
- ☐ p2 Run the health test — [agent]
  - ☐ `pytest tests/test_health.py` — one test passes

_2 steps · 0 yours_

/daridev-pair
Odoo: off · chat-only
Worktree or current branch? → [current branch]
Pace: step by step · straight through · manual steps batched → run
- ☑ p1 health route — route added. Check green.
Plan 1/2 · next p2 health test ([agent])
- ☑ p2 health test — one test passes. Check green.

/daridev-archive
Odoo: off · chat-only
Archive? → yes
Confirm: log 4 lines, no card write → yes
Shipped: the app has a health endpoint.
Spec: `GET /health` returns 200 and `{"ok": true}`.
```

The status block closes the run with the five rows; a light run has no card, so `merged` and
`deployed` are `—` unless the branch exists and is deployed.
