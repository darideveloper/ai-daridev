# Workflow

Audience: a developer or reviewer learning the phases.
Last verified: 2026-12-19

Investigate → plan → validate → do → verify → archive. Two approvals: the plan and the close.
Everything else is reported.

Every ask is a question-tool call — the phase’s prompt as the question, one call per question or one
call for a batch — never a prompt printed and waited behind. Each gate names its own dismissed
outcome: information asks take their documented default, selection asks make no pick, and a
dismissed or declined write gate writes nothing and prints one plain line (`Odoo not updated — …`).
Options adapt to the mode line (off shows chat-only choices, never an Odoo button); a phase invoked
by a campaign never asks, the campaign defaults apply instead.

`pair` asks once for the pace before p1: step by step, straight through, or manual steps batched.
`run` is the default; two gates is the norm and `step` adds one per step, only when you ask for it.
`step stage` also stages each approved step and reports `staged: N files`, so the index is the run
when the close offer arrives.

## The phases

```mermaid
flowchart LR
  P["/daridev-plan<br/>brief + steps + gate"] --> A["/daridev-pair<br/>steps at your pace"]
  A --> R["/daridev-review<br/>probes the Done-when"]
  R --> X["/daridev-archive<br/>closes the card + log"]
  A -. "skip review" .-> X
  L["light: no card"] -.-> A
```

| Command | Does | Never does |
|---|---|---|
| `/daridev-plan` | Splits an idea into ≤10 one-line briefs, or refines one card into `Problem` / `Done when` / 3–7 steps with checks. Audits a plan read-only. | Write code, move a card in check mode, invent a requirement. |
| `/daridev-pair` | Executes the approved steps: check red → minimum code → green → screenshot, then the green dot at the close. Asks the pace once; never implements a `[you]` step without `do it`. | Review itself, archive, move the card, set `1_done`, commit without your yes. |
| `/daridev-review` | Runs the `Done when` probes as the lowest-privilege actor and writes one `Review` block. | Capture evidence, archive, invent a verdict. |
| `/daridev-archive` | Closes a green validated card, or a self-verified one you release, and appends a 4-line log. | Set the green dot, cancel a card, invent a retro. |
| `/daridev-campaign` | Runs the flow over a batch: one worktree per card, plan → pair → integrate to `<user>` → park for promotion → deploy → review → archive. `--human` swaps the promotion park for a Telegram approval gate on the local dev server. | Merge to `<default>`, skip review, waive evidence, archive drift. |
| `/daridev-status` | Reads the card, the branch and the deploy, then prints one five-row block. | Write anything, probe a `Done when`, fetch, capture. |

Each phase ends waiting for your approval — two gates per work item: the plan and the close.
Everything else — a step passing, a card moving to in-progress, a subtask flipping — is reported,
not asked. `step` pace adds one gate per step, only when you ask. `/daridev-status` is the one
read-only report: no gate, and its block is the last output of every close.

The shared `daridev-odoo` contract is not a command; see [Skills](skills.md).

## Commit offer

When a run leaves uncommitted changes, `pair` and `archive` ask once with the branch, the explicit
paths and the message: `Commit and push` (recommended), `Commit, no push`, `Leave it`. The push
targets the card branch `feat/<user>/<slug>` (or `<user>` itself on a current-branch run) only —
never `<default>`, never a merge; a missing
`origin/<user>` also receives the exact base sha. A dismissal
is `Leave it` and is not re-asked; a subagent takes it. A clean tree, or changes from an earlier
turn, prints the message only. A `step stage` run arrives with the index already built: its yes
commits the index and its `N` counts `git diff --cached`.

## The card

```
Problem:      <observed, with the path or surface>
Done when:    <outcome, one per surface>
Out of scope: <one line>
Touched:      <files / systems>
Steps:        a markdown checklist, 3–7 steps, each with owner, check and files
              (subtasks mirror the names; they track, they carry no text)
```

No persona, no separate acceptance criteria. `Done when` names every surface a gate, permission,
limit or export must hold on. The brief above `Steps` is at most 10 lines and `Steps` is 3–7;
anything longer belongs in the conversation or an ADR. The description is the whole plan — a
teammate without Odoo MCP copies it and has every step, check and file. The description zones and
the subtask shape are in [Odoo](odoo.md#the-card-description).

## The two gates

1. **The plan.** Shown before the first write; nothing is written until you approve.
2. **The close.** Every step green, then the green dot / validated move and the log.

A step passing is reported, not asked. `plan check` asks action-changing gaps one at a time while
auditing, and its plan gate lists the changes it made. `step` pace adds a yes after every step. A
`[you]` step is a handoff in any pace: the agent prints the command, files and check, then asks Done / Do it / Leave for later as buttons (Done carries your output as free text).

## Three paths

**Light — no card.** Odoo off, one gate.

```text
/daridev-plan <one-liner>      Odoo: off, one gate
/daridev-plan check            optional; reads the code and runs the checks
/daridev-pair                  consumes the approved plan
/daridev-archive               log + spec sentence, no card
```

**Carded — small fix, no review.** Odoo on, a real card.

```text
/daridev-plan <card>           card + Steps + tracking subtasks
/daridev-pair                  steps, screenshots in the card gallery
/daridev-archive               "skip review" → validated without the green dot
```

**Full — delegated or risky.**

```text
/daridev-plan → /daridev-pair → /daridev-review → /daridev-archive
```

## Pace and handoff

- `run` (default) — every step in order.
- `step` — stop after every step for your yes; `step stage` stages the approved step before the next
  one starts and needs a clean tree before p1.
- `batch` — every `[agent]` step first, then the `[you]` ones as one block, but only those nothing
  later depends on.

A `[you]` step in any pace:

```text
- ☐ p5 "<step>" — [you]

  what:  <the command, click path or value, exactly>
  files: <the step's files: line>
  check: <the step's check: line, or what to look at>
  then:  say done with its output — or "do it" and I take p5.
```

The step line is the only checklist item; `what/files/check/then` are its fields, not checks. Never
touch the files a `[you]` step names while it is open. A plan that changes stops the run.

## Card lifecycle

```mermaid
stateDiagram-v2
  state "02_changes_requested (still In Progress)" as ChangesRequested
  [*] --> Backlog
  Backlog --> Sprint: plan
  Sprint --> InProgress: pair
  InProgress --> InProgress: step passes
  InProgress --> Green: pair close (state only)
  Green --> Validated: review pass
  InProgress --> Validated: skip review
  InProgress --> ChangesRequested: review fail
  ChangesRequested --> InProgress: fix
  Validated --> Done: archive
  Done --> [*]
```

**Green** means approved — `pair` sets `state=03_approved` at its close and leaves the stage
untouched. **Validated** is the column; only `review` moves a card there, so the column — not the
dot — proves someone else looked. A skip-review card lands in the validated column **without** the
green dot. `archive` closes a green validated card as `1_done` and stamps `date_end`. Stage and
state travel in one write; `pair`’s close is the one state-only write.

## One card, one session

The in-progress column is the claim. A session that finds the card changed under it stops and
reloads; two sessions never work the same card. A card owned by another uid keeps its owner and is
reported, never stolen.

One session, one card: the first card a writing phase names binds the session, archived or not; a
second card stops in one line and sends you to a new chat — exceptions: `campaign`, read-only
`status` and standalone `check`; `split` unbound ends the chat there, bound it stops too, and
off-mode slugs bind as well. The contract owns the exact wording.

## Worktree, not branch

`pair` and ad-hoc edits ask once `Worktree or current branch? [worktree]` before the first write,
after the mode line, and keep the answer. At creation the origin branch is canonical's current
branch: it must be your dedicated `<user>` branch (single token, never `<default>`), else `pair`
stops before p1. A worktree is a sibling of the canonical checkout, named `<repo>-<user>-<slug>` and
on `feat/<user>/<slug>` branched from canonical's committed HEAD — the middle segment is the merge target.
`pair` never merges; you merge the card into `<user>` after review and promote `<user>` → `<default>`
yourself. Integrate and promote with fast-forward or merge commit, never a multi-commit squash —
patch detection cannot see it. The close reports `worktree: removed|kept <path>`.

Read-only phases, documentation-only writes and `/daridev-campaign` never ask. OpenCode removes
nothing by itself: removal is `worktree_remove`, or `git worktree remove` + `prune` + `branch -d`
once merged.

## Odoo is per session

The block supplies the project; the session decides whether cards are written. `--odoo` /
`--no-odoo`, a card reference, or your words decide it; `plan` with a pasted one-liner is off
without asking; `plan` with nothing asks once, default no. Every phase prints
`Odoo: on · <project>` or `Odoo: off · chat-only` first. With Odoo off, stories live in the
conversation and only the files are written. Full rules: [Odoo → Mode](odoo.md#mode-and-identity).

## Evidence surface

`pair` asks once `Screenshots from prod, staging or local? [prod]`; `review` asks once
`Probe against prod or local? [prod]`. A probe on local, or on a card that is not deployed, is
recorded as `surface: local — prod unproven`; it can still pass and green the card, and the block
names the surface. It is not a failure.

A step is visual when it changes rendered output or a `Done when` names a user-visible surface;
`plan` marks it `visual: yes`. Every visual step must be gallery-resolved or waived on-mode
(`waived: <reason> — <who> <date>`; temp staging is discarded at `pair` Close and its absence
never blocks `review`/`archive`) and temp-backed off-mode (`/tmp/opencode/daridev-evidence/`
outside the repo, discarded after off `review`/`archive`) — a bare visual step blocks each (at
archive it is drift, archived only on “archive anyway”). A campaign parks a bare visual step
instead of waiving it. Details: [Odoo → Evidence](odoo.md#evidence).

## Memory

```text
docs/records/
├── spec.md        what the product does now, one sentence per behaviour
└── log.md         4 lines per closed card
```

Screenshots are not kept in the repo: on-mode they live only as card attachments (temp staging
under `/tmp/opencode/daridev-evidence/` is discarded at `pair` Close); off-mode the temp files
outside the repo are the evidence until off `review`/`archive` completes.

Lasting decisions are ADRs under `docs/decisions/NNNN-<slug>.md`, numbered per repo from `0001`
(next = highest + 1), referenced by path from the log. Memory is created by the write that needs
it: `pair` for `spec.md`, `archive` for `log.md`. The root is the nearest
`AGENTS.md` with `<!-- daridev:start -->`; memory follows the code, so each code repo has its own.
Legacy paths and blocks: [Reference → Legacy](reference.md#legacy).

## Outside the flow

- `/daridev-plan check` — standalone; reads the code the plan names and runs its `check:` commands,
  no Odoo and no writes; on a card it also backfills `Steps` and updates the subtasks.
- `/daridev-campaign` — runs the flow over a batch, unattended, one worktree per card. Full
  contract: [Campaign](campaign.md). With `--human`, approvals arrive by Telegram instead of a
  second promotion round in the PC.
- `/daridev-plan split` — one idea into ≤10 one-line briefs and, with Odoo on, cards; off, it
  prints the briefs.
- `/daridev-status` — read-only, no gate: one five-row block (done, pushed, merged, deployed,
  next), printed as the last output of every phase close and on demand. It never writes, never runs
  a `Done when` probe and never fetches. Full contract: [Status](status.md).

## Caps

| Thing | Cap |
|---|---|
| Brief above `Steps` | 10 lines |
| `Steps` block | 3–7 steps |
| Review block | 6 lines |
| Log entry | 4 lines |
| Status block | 5 rows |
| Gates per work item | 2 · +1 per step in `step` pace |

## What each phase writes

| Write | Owner |
|---|---|
| description top: the brief and `Steps` | `plan`; `review` for a new or refused step; `campaign` for a park |
| subtasks create/rename/sequence | `plan`; `review` for new steps |
| subtask state | `plan` (open), `pair` (done/drop), `review` (changes and new steps) |
| attachment and `Evidence` gallery | `pair`, the campaign’s re-capture, or a no-MCP teammate |
| `stage_id` + `state` | `plan` (sprint, or in progress when no sprint stage), `pair` (in progress; green dot at close, state only), `review`, `archive` (skip review) |
| `Review` block | `review` |
| `spec.md`, `docs/records/` | `pair` |
| `docs/decisions/NNNN-<slug>.md` | `archive`, on approval |
| `1_done`, `docs/records/log.md` | `archive` |
| `user_ids` | the card only: creation, or the first write when it has none. Subtasks are created with an empty list |
| `tag_ids` | `plan` at creation; `next:you` in the write that changes the next open step |

The full command, key and artifact tables are in [Reference](reference.md).
