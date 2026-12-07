# daridev

Agent skills for building software in small, reviewable slices: a brief you approve, test-first
steps at your pace, and a close you can read in ten seconds. The agent proposes and writes code;
you decide.

[Docs index](docs/README.md) · [Getting started](docs/getting-started.md) · [Workflow](docs/workflow.md)

## The flow

```
/daridev-plan → /daridev-pair → /daridev-review → /daridev-archive
brief + steps    at your pace     probes the        closes the card
+ one gate                        Done-when         + 4-line log
```

Two gates per work item: the plan and the close. Everything else — a step passing, a card moving,
a subtask flipping — is reported, not asked. Review is skipped for light work; the close is not.

## Quickstart

1. Install the skills once per machine:

   ```bash
   git clone https://github.com/darideveloper/ai-daridev.git
   cd ai-daridev
   ./scripts/install.sh
   ./scripts/install.sh --check
   ```

   SSH instead: `git clone git@github.com:darideveloper/ai-daridev.git`. Keep the clone: the
   installed skills and commands are symlinks into it.

2. Give the project a memory root. In the repo where you write code, add:

   ```md
   <!-- daridev:start -->
   <!-- daridev:end -->
   ```

   A block with no keys is valid. A project that already has one needs nothing.

3. Open the agent in that repo and plan:

   ```text
   /daridev-plan "add a health endpoint"
   ```

   A one-liner starts with `Odoo: off`. Approve the plan at the gate.

4. Run it:

   ```text
   /daridev-pair
   ```

5. Close it:

   ```text
   /daridev-archive
   ```

Windows: use WSL and run `./scripts/install.sh`; without WSL, copy `skills/*` and `commands/*.md`
by hand. Details: [Getting started](docs/getting-started.md).

## What you get

- **A plan you approve** — `Problem`, `Done when`, out of scope, and 3–7 steps with a check and an
  owner each.
- **Test-first execution** — the check goes red, the minimum code makes it green, one step at a
  time if you want.
- **A readable record** — `docs/records/spec.md`, a 4-line `log.md`, and ADRs under
  `docs/decisions/`.
- **Optional Odoo** — a card with the plan, tracking subtasks, and a screenshot gallery when the
  session is on.

## Docs

| Doc | Read when |
|---|---|
| [Getting started](docs/getting-started.md) | install, first session, agent setup |
| [Workflow](docs/workflow.md) | phases, gates, card lifecycle, memory |
| [Skills](docs/skills.md) | choose a skill or a variant |
| [Campaign](docs/campaign.md) | run a batch unattended |
| [Status](docs/status.md) | read the five-row block |
| [Odoo](docs/odoo.md) | board preparation, MCP, stages, evidence |
| [Examples](docs/examples.md) | eight exercises, a quiz, a sample transcript |
| [Reference](docs/reference.md) | commands, keys, caps, artifacts |
| [Glossary](docs/glossary.md) | meet a term |
| [Troubleshooting](docs/troubleshooting.md) | something broke |
| [Maintainers](docs/maintainers.md) | change a skill, the installer, or a migration |
| [Decisions](docs/decisions/) | why a lasting choice was made |

The full index and reading paths by role: [docs/README.md](docs/README.md).

## Key terms

| Term | Meaning |
|---|---|
| Card | The Odoo task that carries the plan. Optional. |
| Brief | `Problem`, `Done when`, out of scope, touched files. |
| Step | One action, with a check and an owner. |
| Gate | The plan and the close; everything else is a report. |
| `[you]` | A step only you can do; the agent hands it over. |

Full definitions: [Glossary](docs/glossary.md).

## Requirements and agents

`bash` and `git` are required. Odoo is optional. Visual evidence needs Node and `playwright-cli`
(optional). Python is fetched by `uv` when the Odoo MCP is used.

| Agent | Status | Invoke with |
|---|---|---|
| OpenCode | verified | `/daridev-plan` |
| Claude Code | unverified | `/daridev-plan` (the skill) |
| Codex | unverified | `$daridev-plan` |
| Gemini, Continue, Windsurf, Kiro, Devin | unverified | ask the agent to use the skill |

Only OpenCode has command wrappers installed by `install.sh`; the other agents use the skills
directly.

## Odoo is optional

Odoo is chosen per session. A one-liner is off; `--odoo` or a card reference turns it on. The repo
block supplies the project name, the validated stage, the tags, and the deploy URL. Setup, board
preparation, stages, tags, and evidence: [Odoo](docs/odoo.md).

## Principles

- **Don't invent.** Missing information gets asked, not filled in.
- **The simplest thing that works.** No abstractions for the future.
- **Slice vertically and small.** One brief per session, at most three files.
- **Two gates.** The plan and the close; everything else is a report.
- **Proof, not paperwork.** A probe per `Done when`; screenshots only for visual work.
- **Suggest, don't decide.** Patterns and refactors are your call; a commit lands only on your yes.

## License

MIT. By Hola Mundo. Fork maintained by Dari Developer. See [LICENSE](LICENSE).

Last verified: 2026-12-07
