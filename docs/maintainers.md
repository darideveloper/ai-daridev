# Maintainers

Audience: someone changing the skills, the installer, or a migration.
Last verified: 2026-12-15

## Repo layout

```text
skills/            one folder per phase; SKILL.md is the contract
commands/          OpenCode wrappers; each loads a skill
scripts/           install.sh and docs-check.sh
docs/              product docs
docs/decisions/    ADRs, one per file
```

The root `AGENTS.md` of a target repo is the memory anchor. This repo documents the product; it
does not carry a target project’s `docs/records/`.

## The installer

`scripts/install.sh`:

1. symlinks `skills/*` into `~/.agents/skills` and every agent home that exists;
2. removes old `ai-daridev-*` skill and command links;
3. removes shadowing `~/.config/opencode/skills/daridev-*` copies;
4. symlinks `commands/*.md` into `~/.config/opencode/commands`;
5. creates the two global blocks — `daridev` and `tokens` — in `~/.config/opencode/AGENTS.md`, and
   in the Claude, Gemini and Codex instruction files when that agent’s home exists; migrates each
   existing marker pair separately and keeps a timestamped backup. A file that imports the hub
   `~/.agents/AGENTS.md` (the overlay layout) is skipped by the migrator and accepted by
   `--check` as hub-imported — overlays never restate the blocks;
6. prints the Odoo MCP pointer.

It never installs packages, never edits JSON/TOML, and never touches credentials.

`--check` verifies the links, the commands, the absence of old names and the block. It fails when an
installed agent’s instruction file is missing the block; an agent whose home does not exist is
skipped.

Test in a temporary `HOME`:

```bash
tmp="$(mktemp -d)"
HOME="$tmp" ./scripts/install.sh
HOME="$tmp" ./scripts/install.sh --check
```

Create `$tmp/.claude` to test a second agent’s block.

## Changing a skill

- Keep the frontmatter: `name`, `description`, and `disable-model-invocation: true`.
- Read `skills/daridev-odoo/SKILL.md` before touching a phase; it owns the root, mode, stages, tags
  and evidence rules.
- Do not restate those rules in a phase; link to the contract.
- Keep the render contract: the card carries `- [ ]` and `check:`/`files:`, the chat shows `- ☐`
  and `- ☑`.
- A new user-facing command needs a `commands/daridev-<name>.md` wrapper.
- Update the matching docs and at least one exercise.
- Run `./scripts/install.sh --check` and `./scripts/docs-check.sh`.

## Docs rules

- One canonical home per fact. A summary is allowed when it links to the canonical section.
- Placeholders only: `example.com`, `your-database`, `your-login@example.com`, `<path>`.
- Every doc names its audience and carries `Last verified: YYYY-MM-DD`.
- Every command is copy-pasteable; every exercise has expected output and a verification step.
- Flat files under `docs/`; `docs/README.md` is the index.
- Run `scripts/docs-check.sh` before a docs commit.

## Migrations

### One Odoo identity

The old model had one agent account per developer. The current model is one account per developer,
and that account is the MCP connection. See
[ADR 0001](decisions/0001-single-user-odoo-identity.md).

1. `git pull` in the ai-daridev clone — skills and commands are symlinks, nothing is reinstalled.
2. Create the `agent` and `next:you` tags once, with no project (global).
3. Reassign every open card from `<name> Agent` to `<name>`. Archived cards keep their author.
4. Delete `odoo_assignee_uid`, `odoo_assignee_manual_uid` and `odoo_assignee_manual_name` from every
   committed block.
5. Delete the untracked `.daridev.local` on each machine; `.gitignore` may keep the name.
6. Point `~/.config/odoo-mcp.env` at your own login.
7. Deactivate the agent users in Odoo — never delete them, the chatter keeps their authorship.
8. The first write after the upgrade fills an empty assignee; a card owned by another person is
   reported, never stolen.

A solo repo skips step 3 when it has no agent account.

### Legacy repos

- `docs/ai-daridev/` is read in place and the skill prints `git mv docs/ai-daridev docs/records`.
  If `docs/records/` already exists, stop and ask; never merge two memories.
- Old blocks (`ai-daridev:start`), old slugs (`ai-daridev: story/<slug>`, `engram:`) and suffixed
  `Review (daridev)` / `Review (ai-daridev)` / `Evidence (daridev)` headings are read as the same
  sections; new writes use plain `Review` / `Evidence` headings and normalise on the next write to
  the section.
- `decisions.md` is retired and read-only. The first ADR freezes it: `mkdir -p docs/decisions` and
  `git mv` it to `docs/decisions/legacy-decisions.md` unless that file is already there.
- ADRs are `docs/decisions/NNNN-<slug>.md`, numbered per repo from `0001`, next = highest existing
  + 1; `archive` writes one only when you approve it at the close gate.
- The first skill that writes asks once about folding an existing `openspec/` into the memory; the
  originals stay as history.
- The memory is created by the write that needs it: `pair` creates `docs/records/` and `spec.md`;
  `archive` creates `log.md`. No empty stubs. Screenshots never land in the repo: on-mode they are
  card attachments only (temp staging under `/tmp/opencode/daridev-evidence/`), off-mode the temp
  files outside the repo are the evidence.

## Release and update

`git pull` updates every skill and command because they are symlinks. Run
`./scripts/install.sh --check` after a pull. There is no version tag and no uninstall script; to
remove, delete the symlinks the installer created, the command links and the global block.

## Decisions

Lasting decisions are ADRs under `docs/decisions/NNNN-<slug>.md`. `archive` writes one only when the
close gate approves it. The current model is recorded in
[ADR 0001](decisions/0001-single-user-odoo-identity.md).
