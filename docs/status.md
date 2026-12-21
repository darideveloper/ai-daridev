# Status

Audience: a team member reading the five-row block.
Last verified: 2026-12-19

`/daridev-status` answers “where does this stand?” in one screen. It is read-only: it never writes,
never fetches, never runs a `Done when` probe, never captures and never moves a card. It runs on
demand and as the last output of every phase close.

## Scope

1. A card in the conversation → that card.
2. No card, and a `feat/<user>/<slug>` branch (legacy `feat/<slug>`/`story/<slug>` read the same), or a
   `<repo>-<user>-<slug>` worktree (legacy `<repo>-<slug>` read) → the card `card/<slug>`.
3. No match → list the active cards (not backlog, not validated), limit 20, and ask once with the
   question tool (top subset as options plus free text; dismissed = no selection made).
4. No card at all, or Odoo off → the light flow: `spec.md`, `log.md`, the commit.

No `daridev:start` block → no memory root: the code rows and `done` still print, `archived` never
applies, and `next` is `commit` or `push`.

It never invents a card from a branch name.

## Heads

```text
unplanned · planned · blocked · building · built · changes requested · reviewed · archived ·
cancelled
```

| Head | When | `next` |
|---|---|---|
| unplanned | no `Steps` and no subtasks | `/daridev-plan` |
| planned | steps exist, none closed | `p1 "<step>"` |
| blocked | a `depend_on_ids` card is not `1_done` | `blocked by #<id>` |
| building | some steps closed, some open | `pN "<step>"`, with `(you)` when it is yours |
| built | every step closed, no review pass | `review → archive` |
| changes requested | the review failed | `fix pN, pN` |
| reviewed | validated column, `Review` passes | `/daridev-archive` |
| archived | `1_done` | `promote <user> -> <default>`, `deploy`, or the close line |
| cancelled | cancelled | `— (cancelled)` |

A card reads its steps from `Steps`; no block → legacy, read the subtasks. No card: `planned` when
only the conversation has it, `building` while the change is uncommitted, `built` when it is
committed, `archived` when `log.md` carries the slug.

A card already `1_done` that still has an open step keeps the head `archived`: `done` shows the gap
and `next` names the step. The block reports it, never repairs it.

## Rows

```text
<slug> — <head>
done      <closed>/<total>
pushed    <✓|✗|—>
merged    <✓|✗|—>
deployed  <✓|✗|—>
next      <one act>
```

- `done` — closed steps over total, no glyph (the count and the head say it); a `1_canceled` step
  counts closed. A light run has no count: `done committed` when the change is committed, else
  `done uncommitted`. `done —` for `unplanned` and `cancelled`.
- `pushed` — `✗` when the tree is dirty, when local commits are not on the upstream, or when a
  branch has no upstream and carries commits; `—` when this work has no branch yet or the repo has
  no remote. *Behind* upstream does not flip it.
- `merged` — integrated into `<user>`: `✓` when `git cherry <user> <branch>` leaves no patch, which
  counts a single-commit squash merge; `✗` when patches remain; `—` when there is no branch or the
  tree is dirty (uncommitted work leaves no patch to cherry, which is not merged). A branch that
  is `<user>` itself reads `✓`. A legacy `feat/<slug>` branch measures against `<default>` instead.
- `deployed` — `—` without `deploy_url`, and while `<default>` does not yet contain the work
  (`git cherry <default> <branch>` leaves a patch), since no commit of the card is on the deployed
  surface. `✓` when the probe answers 200 and its `deploy_expect` marker,
  or the sha it reports, is the commit that carries the work; `✗` otherwise.
- `next` — one act, not a list. `you can close the chat` replaces it only when the head is
  `archived`, no row is `✗`, and — when a branch exists — promotion is confirmed.

## From a phase

When `plan` closes, `pair` closes, `review` writes its verdict, or `archive` appends the log, the
block is the last output of the turn: no mode line, no question, nothing after it. A phase that
stopped prints none. In campaign mode, none — the journal is the report. The block reads the state
after the phase’s writes, so `next` names what follows.

## Sources

- `skills/daridev-status/SKILL.md` — the contract.
- [Workflow](workflow.md) — the phases that close with the block.
- [Skills](skills.md) — the inventory.
