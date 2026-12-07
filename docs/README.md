# Docs

Audience: a team member choosing what to read.

Product documentation for the daridev skills. This folder describes how the workflow behaves and how
to install and use it. The memory a project writes — `docs/records/`, `docs/decisions/` — lives in
that project's repo, not here.

## Reading paths

| If you... | Read | Time |
|---|---|---|
| only write code | [Getting started](getting-started.md) → [Examples](examples.md) exercises 1–2 → [Workflow](workflow.md) | 45 min |
| choose a skill or variant | [Skills](skills.md) | 10 min |
| run a batch | [Campaign](campaign.md) | 15 min |
| read the status block | [Status](status.md) | 5 min |
| review or lead | [Workflow](workflow.md) → [Examples](examples.md) exercises 3–4 → [Reference](reference.md) | 60 min |
| administer Odoo | [Odoo](odoo.md) → [Examples](examples.md) exercises 3–4 | 60 min |
| maintain this repo | [Reference](reference.md) → [Maintainers](maintainers.md) → [Decisions](decisions/) | 30 min |
| need one term | [Glossary](glossary.md) | 5 min |

## Documents

| Doc | Read when | Time |
|---|---|---|
| [Getting started](getting-started.md) | first install, first session, agent setup | 15 min |
| [Workflow](workflow.md) | phases, gates, card lifecycle, memory | 20 min |
| [Skills](skills.md) | choose a skill or a variant | 10 min |
| [Campaign](campaign.md) | run a batch unattended | 15 min |
| [Status](status.md) | read the five-row block | 5 min |
| [Odoo](odoo.md) | board preparation, MCP, stages, evidence | 30 min |
| [Examples](examples.md) | practice with eight exercises, a quiz and a transcript | 60 min |
| [Reference](reference.md) | look up a command, key, cap or artifact | 10 min |
| [Glossary](glossary.md) | meet a term | 5 min |
| [Troubleshooting](troubleshooting.md) | something broke | 5 min |
| [Maintainers](maintainers.md) | change a skill, the installer, or a migration | 20 min |
| [Decisions](decisions/) | why a lasting choice was made | as needed |

## Conventions

- One canonical home per fact. A summary is allowed when it links to the canonical section.
- Examples use `example.com`, `your-database`, `your-login@example.com`, `<path>`. Never a real
  instance, database, account, local username or key.
- Every doc names its audience and carries `Last verified: YYYY-MM-DD` once its content is complete.
- Every command is copy-pasteable; every exercise has expected output and a verification step.
- `scripts/docs-check.sh` checks file links, known anchors and the secret scan. Run it before a docs
  commit.

## Sources of truth

| Topic | Source |
|---|---|
| phase behaviour | `skills/*/SKILL.md` |
| skill inventory | [Skills](skills.md) |
| campaign contract | [Campaign](campaign.md) and `skills/daridev-campaign/SKILL.md` |
| status contract | [Status](status.md) and `skills/daridev-status/SKILL.md` |
| Odoo contract | `skills/daridev-odoo/SKILL.md` and [Odoo](odoo.md) |
| installer | `scripts/install.sh` |
| decisions | [Decisions](decisions/) |
| product docs | this folder |

Last verified: 2026-12-07
