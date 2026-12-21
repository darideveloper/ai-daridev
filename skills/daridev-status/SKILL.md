---
name: daridev-status
description: Reports where a card stands in one screen, read-only — done, pushed, merged, deployed and whether the chat can be closed. Runs at the end of every phase close, or on its own. Never writes, never probes a Done-when, never archives.
disable-model-invocation: true
---

# Status

One screen. Read live; the conversation is never proof.

**Mode first, only when called alone.** A card, slug or flag decides; nothing → the card in the
conversation, else `card/<slug>` from the branch, else ask once with the question tool (the Ask
section of `../daridev-odoo/SKILL.md`; dismissed = no selection made, stop). The literal first line:
`Odoo: on · <project> · card #<id> "<name>"` or `Odoo: off · chat-only`.

Read `../daridev-odoo/SKILL.md` before the first read: it owns the root, mode, stages, states and
assignees. Never restate it.

## Scope

1. A card in the conversation → that card.
2. No card, and a `feat/<user>/<slug>` branch (legacy `feat/<slug>`/`story/<slug>` read the same), or a
   `<repo>-<user>-<slug>` worktree (legacy `<repo>-<slug>` read) → the card `card/<slug>`. The slug
   is the branch's last path segment; a worktree resolves by its branch, never by parsing its
   folder name.
3. No match → list the active cards (not backlog, not validated), limit 20, then Ask once with the
   question tool (the Ask section): top subset (first 4 by relevance) as options plus the free-text
   escape for `#id`/name (dismissed = no selection made: print the list and stop).
4. No card at all, or Odoo off → the light flow: `spec.md`, `log.md`, the commit.

No `daridev:start` block → no memory root: the code rows and `done` still print, `archived` never
applies, and `next` is `commit` or `push`, nothing later.

Never invent a card from a branch name.

## Head

`unplanned · planned · blocked · building · built · changes requested · reviewed · archived ·
cancelled`. `<short>` names a step per the Report section of `../daridev-odoo/SKILL.md`.

| Head | When | `next` |
|---|---|---|
| unplanned | no `Steps` and no subtasks | `/daridev-plan` |
| planned | steps exist, none closed | `p1 <short>` |
| blocked | a `depend_on_ids` card is not `1_done` | `blocked by #<id>` |
| building | some steps closed, some open | `pN <short>`, with `(you)` when it is yours |
| built | every step closed, no review pass | `review → archive` |
| changes requested | the review failed | `fix pN, pN` |
| reviewed | validated column, `Review` passes | `/daridev-archive` |
| archived | `1_done` | `promote <user> -> <default>`, `deploy`, or the close line |
| cancelled | cancelled | `— (cancelled)` |

A card reads its steps from `Steps`; no block → legacy, read the subtasks. No card: `planned` when
only the conversation has it, `building` while the change is uncommitted, `built` when it is
committed, `archived` when `log.md` carries the slug.

A card already `1_done` that still has an open step keeps the head `archived`: `done` shows the gap
and `next` names the step. The archive gate was missed once; the block reports it, never repairs it.

## Read

One card read: `name, stage_id, state, date_end, write_date, description, child_ids`.
Then, read-only: `git status --porcelain`, `git log @{u}..HEAD`, `git cherry <user> <branch>`,
`git cherry <default> <branch>` and `git worktree list`, one GET on `deploy_url`, and the memory
under the root. Read git where the
card's branch lives — the worktree when there is one — and the memory from the canonical checkout.
Never `git fetch`: behind-ness prints `N behind (stale — last fetch <when>)` unless I say fetch.
Never run a Done-when probe, capture, or write.

## Rows

```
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
  counts a single-commit squash merge; `✗` when patches remain; `—` when there is no branch, the
  tree is dirty (uncommitted work leaves no patch to cherry, which is not merged), or `<default>`
  is unresolved and the branch is legacy. A branch that is `<user>` itself reads `✓`. A legacy
  `feat/<slug>` branch measures against `<default>` instead.
- `deployed` — `—` without `deploy_url`, and while `<default>` does not yet contain the work
  (`git cherry <default> <branch>` leaves a patch), since no commit of the card is on the deployed
  surface. `✓` when the probe answers 200 and its `deploy_expect` marker, or
  the sha it reports, is the commit that carries the work; `✗` otherwise. One GET, five seconds, one
  retry.

## Close

`you can close the chat` replaces `next` only when the head is `archived`, no row is `✗`, and —
when a branch exists — promotion is confirmed (`git cherry <default> <branch>` leaves no patch).

## From a phase

When `plan` closes, `pair` closes, `review` writes its verdict, or `archive` appends the log, print
the block as the last output of the turn: no mode line, no question, nothing after it. A phase that
stopped prints none. In campaign mode, none — the journal is the report. The block reads the state
after the phase's writes, so `next` names what follows, never the phase that just ran.

## Never

Write anything (card, git, docs, screenshots), run a Done-when probe, fetch, capture, move or close a
card, restate a review verdict, count an `—` as a failure.
