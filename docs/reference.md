# Reference

Audience: anyone looking up a command, key, cap or artifact.
Last verified: 2026-12-15

## Commands

| Command | Modes and flags | Writes |
|---|---|---|
| `/daridev-plan` | `split`; `check`; `check --no-tests`; a card; a one-liner; nothing. `--odoo` / `--no-odoo`. `refine` rewrites an existing `Steps` block. `show writes` prints the card payloads; `show audit` prints the audit detail. | No code. Card mode writes the description, the subtasks and the sprint move on approval when Odoo is on; off, it prints them. |
| `/daridev-pair` | Pace `run` (default), `step`, `step stage` or `batch`; `--odoo` / `--no-odoo`. | Code and tests at the approved steps; the green dot at the close; the evidence gallery. |
| `/daridev-review` | A card; `--no-odoo`; the surface question; self mode is allowed. | One `Review` block; the validated move; step flips; the gallery check; missing work appended. |
| `/daridev-archive` | A card or slug; `--no-odoo`; **skip review**. | `1_done`, `date_end`, the log; an ADR on approval. |
| `/daridev-campaign` | `tags:Shell,Terminals`; `cards:#14842 "#14850"`; `fresh`; `--dry-run`; `--parallel N` (default 4); `--max N` (default 10). Always Odoo-on. | One worktree per card, merge, deploy wait, review, archive. Full contract: [Campaign](campaign.md). |
| `/daridev-status` | A card or slug. | Nothing; read-only. |

`plan` with a pasted block is a standalone check, not a plan. A one-liner is card mode with Odoo
off. A multi-line pasted block is a standalone check; a one-liner is card mode with Odoo off. A
bare number is not a card: `14842` is reported and treated as standalone.

## Config

The canonical key table. The block lives in the repo’s `AGENTS.md`; the nearest block wins. A
marker-only block is valid for a files-only repo.

| Key | Required | Meaning |
|---|---|---|
| `odoo_project` | Odoo on | Exact project name. Zero or two matches stops the skill and lists the real ones. |
| `odoo_stage_done` | Odoo on | The validated column. Must match exactly one stage inside the project. |
| `card_tag` | Odoo on | The primary tag. Must match exactly one tag; a tag scoped to another project is ignored. |
| `card_tag_extra` | optional | A second tag, same matching rules. |
| `deploy_url` | campaign | The deploy signal: after your promotion of `<user>` to main is detected, wait 100s and request it four times (~400s). `skip` means no wait and the app root is probed. |
| `deploy_expect` | optional | A commit marker the deploy response must contain. |
| `dev_cmd` | `--human` only | Command that raises the worktree dev server for the Telegram gate; run with `PORT` set. Absent, `--human` stops in pre-flight. |
| `dev_url` | optional | Readiness probe URL for that server; `{port}` is substituted. Defaults to `http://127.0.0.1:{port}/`. |
| `odoo_assignee_uid` | removed | Legacy. Delete it; identity is the MCP uid. |
| `odoo_assignee_manual_uid` | removed | Legacy. Delete it. |
| `odoo_assignee_manual_name` | removed | Legacy. Delete it. |

Rules:

- `odoo_project` is exact; `card_tag` and `card_tag_extra` are exact and must be global or scoped to
  the project. Zero or two matches stops the skill.
- `Sprint Backlog` and `In Progress` need no key: they are the stages whose names match,
  case-insensitive. Zero or two matches asks once.
- The switch is per session, not in the block: `--odoo`/`--no-odoo`, a card, your words, or the
  documented default. Every phase prints the mode first.
- Unknown keys are ignored; old `ai-daridev` blocks are read unchanged.
- The identity is never in the block; it is the MCP account’s uid.
- One account per developer; the card’s assignee is that account.

## Caps

| Thing | Cap |
|---|---|
| Brief above `Steps` | 10 lines |
| `Steps` block | 3–7 steps |
| Review block | 6 lines |
| Log entry | 4 lines |
| Status block | 5 rows |
| Gates per work item | 2 · +1 per step in `step` pace |
| Screenshot | 1600×1000, ≤500 KB |
| A step’s change | >50 lines or >3 files stops and asks |

## Artifacts

| Artifact | Where |
|---|---|
| Spec | `docs/records/spec.md` — one sentence per behaviour |
| Log | `docs/records/log.md` — 4 lines per closed card |
| Evidence temp | `/tmp/opencode/daridev-evidence/<date>-<slug>/pN-<step>.png` — staging on-mode (discarded at `pair` Close), evidence off-mode (discarded after off `review`/`archive`) |
| Decisions | `docs/decisions/NNNN-<slug>.md` |
| Card plan | the description top: `Problem`, `Done when`, out of scope, touched, `Steps` |
| Review | `Review` on the card |
| Evidence gallery | `Evidence` on the card; attachments on the card; one image or `waived:` line per visual step |
| Slug line | `<p><em>daridev: card/<slug></em></p>` |

## Writes

| Write | Owner |
|---|---|
| description top: the brief and `Steps` | `plan`; `review` for a new or refused step; `campaign` for a park |
| subtasks create/rename/sequence | `plan`; `review` for new steps, with their `Steps` line |
| subtask state | `plan` (open), `pair` (done/drop), `review` (changes and new steps) |
| attachment on the card | `pair`, the campaign’s re-capture, or a no-MCP teammate |
| `Evidence` gallery | `pair`, the campaign’s re-capture, or a no-MCP teammate |
| `stage_id` + `state` | `plan` (sprint, or in progress when no sprint stage), `pair` (in progress; green dot at close, state only), `review`, `archive` (skip review) |
| `Review` block | `review` |
| `spec.md`, `docs/records/` | `pair` |
| `docs/decisions/NNNN-<slug>.md` | `archive`, on approval |
| `1_done`, `docs/records/log.md` | `archive` |
| `user_ids` | the card only: creation, or the first write when it has none. Subtasks are created with an empty list |
| `tag_ids` | `plan` at creation; `next:you` in the write that changes the next open step |

## Agents

| Agent | Status | Invoke with |
|---|---|---|
| OpenCode | verified | `/daridev-plan` (command wrapper) |
| Claude Code | unverified | `/daridev-plan` (the skill) |
| Codex | unverified | `$daridev-plan` |
| Gemini, Continue, Windsurf, Kiro, Devin | unverified | ask the agent to use the skill |

Only OpenCode has command wrappers installed. Every skill sets `disable-model-invocation: true`;
the model does not invoke it on its own.

## Legacy

- `docs/ai-daridev/` is read in place; the skill prints `git mv docs/ai-daridev docs/records`. If
  both exist, stop and ask; never merge two memories.
- Old blocks (`ai-daridev:start`), old slugs (`ai-daridev: story/<slug>`, `engram:`) and suffixed
  `Review (daridev)` / `Review (ai-daridev)` / `Evidence (daridev)` headings are read as the same
  sections; new writes use plain `Review` / `Evidence` headings and normalise on the next write to
  the section.
- `decisions.md` is retired and read-only. The first ADR freezes it: `mkdir -p docs/decisions` and
  `git mv` it to `docs/decisions/legacy-decisions.md` unless that file already exists.
- The first skill that writes asks once about folding an existing `openspec/` into the memory; the
  originals stay as history.
- An old `Evidence (ai-daridev)` tail is preserved unless you approve collapsing it to one
  attachment pointer.
- Legacy assignee keys are deleted; the MCP uid is the identity.

## Where the truth lives

| Topic | Source |
|---|---|
| phase behaviour | `skills/*/SKILL.md` |
| skill inventory | [Skills](skills.md) |
| Odoo contract | `skills/daridev-odoo/SKILL.md` and [Odoo](odoo.md) |
| campaign | [Campaign](campaign.md) and `skills/daridev-campaign/SKILL.md` |
| status | [Status](status.md) and `skills/daridev-status/SKILL.md` |
| installer | `scripts/install.sh` |
| decisions | [Decisions](decisions/) |
| docs index | [Docs](README.md) |
| exercises | [Examples](examples.md) |
