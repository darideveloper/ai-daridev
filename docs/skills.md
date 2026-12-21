# Skills

Audience: a team member choosing a skill or a variant.
Last verified: 2026-12-19

daridev ships eight skills: six user-facing skills, one shared contract and one channel helper.
In OpenCode each user-facing skill also has a command wrapper; the contract and the helper have none.

## Inventory

| Skill | Kind | Use when | Main variants | Writes |
|---|---|---|---|---|
| `daridev-plan` | phase | you have an idea, a card, or a plan to audit | split, check, card, one-liner, `refine`, `show writes`, `show audit` | no code; the card description, subtasks and sprint move on approval |
| `daridev-pair` | phase | a plan is approved and you want it executed | `run`, `step`, `batch`, `[you]` handoff, no-MCP | code and tests, the green dot, evidence |
| `daridev-review` | phase | someone else built a card | pass/fail, `self-reviewed`, prod/local | one `Review` block, the validated move, step flips |
| `daridev-archive` | phase | a card is green and validated, or self-verified | green close, `skip review`, ADR | `1_done`, `date_end`, the log, an ADR |
| `daridev-campaign` | companion | a batch should run unattended | tags/cards/fresh, `--dry-run`, parallel/max, resume | one worktree per card, merge to `<user>`, park for promotion, deploy, review, archive |
| `daridev-status` | companion | you need one screen on where the work stands | card, branch, list, light | nothing; read-only |
| `daridev-telegram` | helper | never directly; campaign `--human` reads it | send package, poll verdicts | Telegram messages only; it owns the channel mechanics, never the cards |
| `daridev-odoo` | contract | never directly; every phase reads it | on/off, identity, stages, tags, evidence | no writes of its own; it owns the rules, including the read contract |

## When to use

| Situation | Use |
|---|---|
| An idea with no card | `/daridev-plan` `split` |
| One card to refine | `/daridev-plan <card>` |
| A plan to audit | `/daridev-plan check` |
| Approved steps to execute | `/daridev-pair` |
| Someone else's card to verify | `/daridev-review` |
| A green validated card to close | `/daridev-archive` |
| A batch, unattended | `/daridev-campaign` |
| A batch with your approval by phone | `/daridev-campaign --human` |
| “Where am I?” | `/daridev-status` |
| The Telegram gate mechanics | read [Campaign](campaign.md#the-telegram-gate---human); never invoke `daridev-telegram` |
| The shared Odoo rules | read [Odoo](odoo.md); never invoke `daridev-odoo` |

## Plan

`daridev-plan` writes no code. It has five entry points:

- **`split`** — one idea into ≤10 one-line briefs; the first is a walking skeleton. At the gate button (Create cards recommended; Esc = briefs only) with Odoo on it
  creates cards in the backlog with `sequence` max+10, the resolved tags, the
  assignee and `depend_on_ids`; off, it prints the briefs.
- **`check`** — audits a plan against the code: asks action-changing gaps one at a time, auto-fixes
  the rest, and lists its changes at the gate, where the writes button decides Update Odoo / Chat
  only. A pasted multi-line block is standalone; a card
  inside makes it the workflow check, which also backfills `Steps` and updates the subtasks on its
  card. `--no-tests` reads the code and skips the `check:` commands.
- **Card** — `Problem`, `Done when`, `Out of scope`, `Touched` and 3–7 steps with a check and an
  owner, visual steps marked `visual: yes`. The gate shows the brief and steps; the button (Update
  Odoo card recommended; Esc = chat only) with Odoo on writes the description, the subtasks and the
  sprint move; off, it prints the brief and steps.
- **One-liner** — card mode with Odoo off.
- **Nothing** — asks whether you want to split, plan a card, or check a plan, then stops.

`refine` rewrites an existing `Steps` block and reconciles the subtasks; `show writes` prints the
card payloads; `show audit` / `full report` expands the audit detail.

## Pair

`daridev-pair` executes the approved steps:

- **Open** — card, pasted brief, or approved plan. Read `depend_on_ids` first; a blocker stops the
  run. In the canonical checkout it asks `Worktree or current branch? [worktree]`; creation reads
  canonical's dedicated `<user>` branch and branches `feat/<user>/<slug>` from its HEAD in a
  `<repo>-<user>-<slug>` worktree — any other origin branch stops before p1, and a resume inside
  `feat/<user>/<slug>`, or on `<user>` itself after a current-branch run, takes `<user>` from the
  middle segment or the branch itself. Documentation-only and read-only work skips it.
- **Pace** — `run` (default), `step` (a yes after every step), `batch` (agent steps first, then the
  manual ones). `step stage` also stages each approved step (`git add -A`, `staged: N files`).
- **Handoff** — a `[you]` step prints `what`, `files`, `check` and `then`, and waits for `done` or
  `do it`. It is never implemented without `do it`.
- **Per step** — check red, minimum code, check green, screenshot when visual (`visual: yes`), flip
  the subtask. A visual capture that is impossible hands off as `[you]`; it never flips on a code
  line alone.
- **Stops** — a design decision not in the plan, adding something not asked, a test change, two
  attempts without green, >50 lines or >3 files, an impossible visual capture.
- **Close** — every step green, evidence complete or waived (`Evidence: N/M visual steps attached
  · K waived`; off: `N/M temp · uploaded 0`), and your yes: the green dot
  (`state=03_approved`, stage untouched), a spec sentence when behaviour changed, the commit offer,
  the no-MCP upload block when needed, then the status block.

## Review

`daridev-review` reviews a card someone else built:

- Ask once: `Probe against prod or local? [prod]`. Local or not deployed records
  `surface: local — prod unproven`; it can still pass.
- Probe every `Done when` as the lowest-privilege actor; a claim you cannot prove is FAIL.
- Check the gallery: each visual label matches its `Steps` line and its subtask; the image is on the
  card and resolves (a legacy attachment on the subtask is accepted). A visual step with no
  resolving image and no waiver is bare — an evidence FAIL for that step. Missing temp staging is
  never bare on-mode; off-mode, review grades the same-machine temp files it has seen.
- Pass (probes pass, no evidence FAIL): flip the passing steps, move to the validated column and
  set `03_approved`, write the `Review` block. Evidence-only fail (probes pass, a step bare):
  write the block, yellow only the bare steps, no validated move. Fail: `state=02_changes_requested`,
  move to In Progress, turn the failing steps yellow, and append missing work to `Steps` and new
  subtasks.
- Self mode is allowed; the block says `self-reviewed`. It never captures or uploads.

## Archive

`daridev-archive` closes finished work:

- Every step must be `1_done` or `1_canceled`, and every visual step gallery-resolved or waived
  on-mode (temp-backed off-mode); bare steps are drift.
- After the gates, the drift word and the ADR answer, it asks twice before any write — archive this
  card, then confirm the exact consequences; a no or a dismissal stops with zero writes. Every
  manual path (normal, **skip review**, **archive anyway**, off-mode); campaign exempt.
- Green validated → `state=1_done`, `date_end` if empty, `next:you` cleared.
- Active column, all steps closed, and you pick **Archive skipping review** at Q1 → one write with
  `stage_id=<validated>`, `state=1_done`, `date_end`; **no green dot**.
- A behaviour change with no spec sentence, or a bare visual step, is drift; continuing takes the
  **Archive anyway** button at Q1, and the log's `Shipped:` line records the evidence state.
- Ask once `Lasting decision on this card? [y/N]`; a yes writes an ADR.
- Log format, 4 lines:

```markdown
## <slug> — <date>
Shipped: <one line, plus the proof when review was skipped>.
Decided: docs/decisions/NNNN-<slug>.md — only when written this run or already covering the card.
Follow-up: <only when a card exists — #id>
```

- ADR format, ≤15 lines: `# <title>`, `Decided: <date>`, `Because:`, `Alternatives:`, `Consequence:`.
- A follow-up that matters becomes a card now or is dropped. Then the commit offer and the status
  block.
- Off: no card, no stage; the temp evidence check still applies (missing is drift) — the log, the
  spec sentence, an ADR and the commit offer only.

## Campaign

`daridev-campaign` runs the flow over a batch: one worktree per card, plan, pair, integrate to
`<user>`, park for your promotion to `<default>`, then wait for the deploy, re-capture, review,
archive, and park what needs you. `<user>` is always the operator's branch — teammates' cards go
manual `pair`. It never merges to `<default>`, skips review or waives evidence.
With `--human`, the promotion park becomes a Telegram approval gate: review runs on the worktree
dev server, the evidence package asks on your phone, and only your approve archives. Full
contract: [Campaign](campaign.md).

## Status

`daridev-status` prints one five-row block — done, pushed, merged, deployed, next — and never writes,
fetches, probes a `Done when` or captures. It runs at the end of every phase close and on demand.
Full contract: [Status](status.md).

## The Odoo contract

`daridev-odoo` is not a command. It is the shared contract every phase reads before its first write:
the session mode, identity, project and stage lookup, the read contract, tags, assignees, the
description zones, the subtasks and the evidence upload. The rules live in [Odoo](odoo.md) and in
`skills/daridev-odoo/SKILL.md`; what a session costs is [Tokens](tokens.md).

## Commands vs skills

- OpenCode gets six command wrappers in `~/.config/opencode/commands`; each loads the matching skill.
- The contract and the Telegram helper have no wrapper.
- Every skill sets `disable-model-invocation: true`; the model does not invoke it on its own.
- Only OpenCode is verified. The other clients use the skill directly; see
  [Getting started](getting-started.md#agents).

## Where the files live

- `skills/<name>/SKILL.md` — the contract.
- `commands/<name>.md` — the OpenCode wrapper.
- `~/.agents/skills/<name>/SKILL.md` — the installed skill.
