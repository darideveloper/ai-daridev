# Getting started

Audience: a developer installing daridev for the first time.
Last verified: 2026-12-07

## Prerequisites

- `bash` and `git`.
- An agent. OpenCode is verified; Claude Code, Codex, Gemini, Continue, Windsurf, Kiro and Devin
  are documented but unverified.
- Optional Odoo: `uv`, an Odoo 17–18 account and an API key. See [Odoo](odoo.md).
- Visual evidence: Node, `playwright-cli` and a browser (required to capture a visual step;
  `install.sh --check` warns when either is missing); ImageMagick `convert` for the 500 KB cap.

Python does not need to be installed on the host: `uv` fetches it for the Odoo MCP.

## Install

Install once per machine:

```bash
git clone https://github.com/darideveloper/ai-daridev.git
cd ai-daridev
./scripts/install.sh
./scripts/install.sh --check
```

SSH alternative:

```bash
git clone git@github.com:darideveloper/ai-daridev.git
```

Keep the clone. `install.sh` symlinks `skills/*` into the agent homes and `commands/*.md` into
`~/.config/opencode/commands`, so deleting the folder breaks the install.

What `install.sh` does:

1. symlinks the skills into `~/.agents/skills` and every installed agent home;
2. removes old `ai-daridev-*` skill and command links;
3. removes `~/.config/opencode/skills/daridev-*` copies that would shadow the links;
4. symlinks the commands into `~/.config/opencode/commands`;
5. creates the two global instruction blocks — `daridev` for the workflow, `tokens` for output,
   read and session hygiene — in `~/.config/opencode/AGENTS.md`, and in the Claude, Gemini
   and Codex instruction files when that agent’s home exists; migrates each existing marker pair
   separately and keeps a timestamped backup;
6. prints the Odoo MCP pointer.

It never installs packages, never edits JSON/TOML and never touches credentials.

`--check` verifies the links, the commands, the absence of old names and the block. It fails when an
installed agent’s instruction file is missing the block; re-run the installer to fix it.

### Windows

Use WSL and run `./scripts/install.sh`. Without WSL, copy `skills/*` into the agent’s skills
directory and, if you use OpenCode, `commands/*.md` into `~/.config/opencode/commands`; the
skills have no dependencies.
The Odoo MCP wrapper is bash, so native Windows needs the route in
[Odoo → Windows](odoo.md#windows).

### Update and uninstall

`git pull` updates the skills and commands because they are symlinks. To uninstall, remove the
symlinks the installer created, the command links and the blocks it created; there is no uninstall
script.

## Give the project a memory root

In the repo where you write code, add:

```md
<!-- daridev:start -->
<!-- daridev:end -->
```

A block with no keys is valid for a files-only repo. The nearest block wins, so a subproject can
have its own block and its own `docs/records/`. A project that already has one needs nothing. The
block supplies the Odoo project and its parameters; whether a session writes cards is decided per
session.

## First session

Exercise 1: a light task with no Odoo.

```bash
mkdir -p /tmp/daridev-lab
cd /tmp/daridev-lab
git init
printf '<!-- daridev:start -->\n<!-- daridev:end -->\n' > AGENTS.md
```

Open the agent in `/tmp/daridev-lab` and run:

```text
/daridev-plan "add a /health endpoint that returns ok"
```

Approve the plan at the gate, then:

```text
/daridev-pair
```

Choose **current branch** at the worktree question and **run** at the pace question. Finish with:

```text
/daridev-archive
```

Expected:

- the first line is `Odoo: off · chat-only`;
- the plan has `Problem`, `Done when` and 3–7 steps;
- `docs/records/spec.md` carries one sentence for the new behaviour;
- `docs/records/log.md` carries a 4-line entry; no card exists.

If something breaks, see [Troubleshooting](troubleshooting.md).

## Reading the output

- **Mode line** — `Odoo: off · chat-only` or `Odoo: on · <project> · card #<id> "<name>"`. It is
  the first line of every phase.
- **Plan gate** — the brief and steps; nothing is written until you approve.
- **Step report** — `Plan 2/3 · next p3 "<step>" ([agent|you])`.
- **Status block** — five rows: done, pushed, merged, deployed, next. It closes every phase.

You do not need the internals to use the flow. The phases ask the questions.

## Agents

| Agent | Status | Invoke with |
|---|---|---|
| OpenCode | verified | `/daridev-plan` |
| Claude Code | unverified | `/daridev-plan` (the skill) |
| Codex | unverified | `$daridev-plan` |
| Gemini, Continue, Windsurf, Kiro, Devin | unverified | ask the agent to use the skill |

Only OpenCode has command wrappers installed by `install.sh`. Every skill sets
`disable-model-invocation: true`, so the model does not invoke it on its own; you or your client
invokes it. If the agent cannot invoke a skill, open `~/.agents/skills/<name>/SKILL.md` and follow
it.

## Next

- [Skills](skills.md) — every skill, its variants and when to use it.
- [Workflow](workflow.md) — phases, gates, lifecycle.
- [Campaign](campaign.md) and [Status](status.md) — batch runs and the five-row block.
- [Examples](examples.md) — eight exercises and a quiz.
- [Odoo](odoo.md) — the optional board.
