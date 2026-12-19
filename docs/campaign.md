# Campaign

Audience: a team member running a batch of cards unattended.
Last verified: 2026-12-15

`/daridev-campaign` is the scheduler. It never implements and never reviews: subagents do, and one
closer serializes `main`. One invocation authorizes the writes in **The gate** and the local actions
in **The card loop**. A campaign is always Odoo-on; no `odoo_project` stops in one line.

## Inputs

```text
/daridev-campaign                          # list the in-progress column and ask
/daridev-campaign tags:Shell,Terminals
/daridev-campaign cards:#14842 "#14850"
/daridev-campaign fresh                     # ignore the journal
/daridev-campaign --dry-run cards:#<id>
```

- Selection is the cards the invocation names, in order. None named → list the in-progress column,
  excluding archived, cancelled, hidden subtasks, backlog and validated, and ask once. It never
  auto-starts a batch.
- `--parallel N` (default 4), `--max N` (default 10).
- `--dry-run` prints the pre-flight questions, the batch, the gate and every write, then stops with
  no Odoo write, branch, worktree or journal.
- A card owned by another uid is skipped and reported. A card whose next open step is `[you]` is a
  handoff: listed and skipped.
- Ready means every `depend_on_ids` blocker is `1_done` outside Cancelled; otherwise it prints
  `Blocked by #<id> "<name>" — <stage> · <state>`.
- A card with a brief and neither `Steps` nor subtasks is planned in pre-flight. A card with nothing
  to plan from parks as `- [ ] p1 Decide needs brief — [you]`. The batch is provisional until those
  plans exist.

## Pre-flight

Before any question: the canonical checkout, default branch, clean, `pull --ff-only`-able, or stop
before any work. Never pre-flight from a card worktree.

One round, then silence. Ask everything once, one entry per row, before the gate; after the answer
the run asks nothing until the report. Ask only what the block and the selection do not answer:

| Question | Default when unanswered |
|---|---|
| the resolved batch: ids and names | the selection as chosen |
| surface: `prod`, `staging` or `local` | `prod` when the `deploy_url` answer is not `skip`, else `local` |
| `deploy_url` and `deploy_expect` for `<repo>` | `skip` |

`surface` is one surface for the whole card; the captures and review’s probes both run on it. The
default follows the `deploy_url` answer: a `skip` run has nothing to deploy, so the app root is probed
and the surface is recorded unproven. Every answer worth keeping is printed as its block line.

## The gate

One table — card, next open step, owner, blockers, branch, worktree, and a park reason with no branch
— then one question. Print the surface and the `deploy_url` (or `skip`). The gate authorizes:

- moving each card to the in-progress column (`stage_id` + `state=01_in_progress`); a card already at
  `03_approved` keeps that state, and one re-entering from the validated column keeps its column;
- the pre-flight planner applying each plan — description, `Steps`, subtasks, `next:you`;
- flipping steps to `1_done`, attaching screenshots and appending or re-capturing the gallery,
  reconciling `next:you` against the new next open step and an empty `user_ids`;
- committing the worktree, pushing, fetching, rebasing, running the suite, `merge --ff-only` into
  `main`, reverting a landed card, pushing `main`;
- waiting for the deploy (100s, then up to four probes of `deploy_url`, ~400s), re-capturing each
  visual step and running review’s probes on that surface; `skip` means no wait, the app root is
  probed, and there is no re-capture;
- the green dot in place at pair’s close; review’s validated move; review’s fail (`03→02`);
- archiving each green card (`state=1_done`, `date_end` when empty), then committing and pushing
  `log.md`;
- removing the card’s worktree and discarding its evidence temp folders after a successful archive.

It never skips review, waives evidence, archives drift, creates a visible `1_canceled`, runs a
destructive non-code step, `rm -rf`s a worktree, force-pushes, or touches a card from another
project. It parks instead.

## The card loop

Subagents read the phase `SKILL.md` and `skills/daridev-odoo/SKILL.md`; they cannot invoke a skill
because every skill sets `disable-model-invocation: true`.

One worktree per card, `--parallel` in flight, one closer. Where the loop starts is the card’s entry.

1. **Implementer.** `worktree_create <repo>-<slug>`, `session_move` in, branch `feat/<slug>`, run
   `/daridev-plan check --no-tests` on every card, then `/daridev-pair`. A card planned in pre-flight
   already carries its `Steps`. A plan change or a decision parks the card. A `[you]` step mid-card
   parks on that step. It returns `complete`, `blocked` or `partial`; anything but `complete` is
   parked, never integrated.
2. **Integrate.** Commit the worktree on the branch, fetch, rebase onto `origin/main`, install only
   when needed, run the full suite. Conflict or red → park. Then `merge --ff-only` and push.
3. **Deploy wait and re-capture.** 100s, then the `deploy_url` (HTTP 200, plus `deploy_expect` when
   declared); four attempts, ~400s. Exhausted → park that card only. Green → a capture subagent
   re-runs each visual step on that surface at 1600×1000, masked, under
   `flock /tmp/opencode/playwright.lock`, saves temp staging under
   `/tmp/opencode/daridev-evidence/<date>-<slug>/` (kept till cleanup, section 6), and replaces that
   step’s `Evidence` entry. A
   failed or unreproducible capture parks the card.
4. **Review.** A fresh subagent runs `/daridev-review` in campaign mode; it probes the surface and
   never asks. Approved → it adds the validated move. Changes requested → the scheduler reverts the
   landed commit, pushes, waits for the deploy to prove the revert is live, then
   `git reset --hard origin/main` on the branch. Three reverts, then park.
5. **Archive.** `/daridev-archive` on the card from the canonical checkout, never the card’s
   worktree; then commit and push `log.md`. The worktree is removed only after a successful archive.
   Drift parks. A lasting decision found while implementing parks the card; found at archive, it
   parks the card before it closes — the answered step is the ADR approval.
6. **Clean up.** Stop any dev server, `git worktree remove`, `prune`, `branch -d` (merged only),
   `fetch -p`; an archived card's evidence temp folders (`/tmp/opencode/daridev-evidence/*-<slug>/`)
   are discarded. Parked cards keep their worktree and temp.
7. **Recompute.** The archive freed dependents; continue until nothing is ready, `--max` is reached,
   or three cards in a row end parked.

## Park

A park is one `[you]` step:

```text
- [ ] pN Decide <blocker> — [you]
```

Its line in `Steps` carries what blocked it and how to unblock it; `sequence = index × 10`;
`display_in_project=False`; `next:you` when it is next. A card review failed keeps its
`02_changes_requested`; one parked at archive keeps its `03_approved`; those two add the step and
write no state. Any other card parks at `01_in_progress`. If the next open step is already `[you]`,
create nothing and only reconcile the tag. Every park is reported.

## Journal

`/tmp/opencode/campaign/<repo>-<YYYYMMDD-HHMM>/` — `journal.jsonl` plus one `<slug>.json` per card.
Per card: state, id, slug, branch, worktree path, last integrated sha, deploy attempts, revert count
(carried across re-entries), strikes, park reason. The last line is
`closed <iso> <archived>/<parked>`; without it the journal is live. Only the scheduler writes it;
never in the repo, never committed. One campaign per repo: a journal without its `closed` line
refuses a second run.

## Limits

- Three reverts per card, counted across re-entries.
- 45 minutes of work per card, after which it parks; the deploy wait and capture pass excluded.
- `--max` cards per run.
- Three cards in a row ending parked stop the run; a card that does not park resets the count.

## Resume

Read the last closed journal of this repo. Archived cards are skipped; a parked card whose `[you]`
step is now `1_done` re-enters; a card from the validated column goes straight to archive; an
existing worktree is reused, a missing one recreated. `fresh` ignores it.

## Report

```text
Campaign <repo> · <start> → <end> · <n>/<m> archived · <k> parked
| card | result | merge | deploy | evidence | worktree |
|---|---|---|---|---|---|
| #14842 "retry upload" | archived 1_done | a1b2c3d | ok 1/4 | p1..p4 | removed |
| #14850 "billing export" | parked [you] p5 | — | — | — | kept |
Next: flip the [you] steps above; archive <n> cards to unblock <list>.
```

## Sources

- `skills/daridev-campaign/SKILL.md` — the contract.
- [Skills](skills.md) — the inventory and when to use it.
- [Workflow](workflow.md) — the single-card flow it batch-runs.
