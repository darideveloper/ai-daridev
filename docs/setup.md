# Setup

Requirements: `bash` and `git`. Python, Node and Engram are not needed. Odoo is optional and
chosen per session. `playwright-cli` is used for browser evidence; ImageMagick `convert` is
optional for the screenshot cap.

## Install

```bash
git clone git@github.com:darideveloper/ai-daridev.git
cd ai-daridev
./scripts/install.sh
./scripts/install.sh --check
```

`install.sh` is idempotent and does exactly this:

1. symlinks `skills/*` into `~/.agents/skills` and into every installed agent that has a home
   (`~/.claude`, `~/.codex`, `~/.gemini`, `~/.continue`, `~/.codeium/windsurf`, `~/.kiro`,
   `~/.config/devin`);
2. removes the old `ai-daridev-*` skill links and command links, so only one command set exists;
3. removes `~/.config/opencode/skills/daridev-*` copies, because OpenCode gives that directory
   precedence and a stale copy would shadow the link;
4. symlinks `commands/*.md` into `~/.config/opencode/commands`;
5. replaces the global instruction block (`<!-- ai-daridev -->` or `<!-- daridev -->`) with the
   current one, keeping a timestamped backup;
6. prints the Odoo MCP snippet.

It never installs packages, never edits JSON/TOML, never touches credentials. `--check` verifies
the links, the commands, the absence of the old names and the global block.

A `git pull` is enough after the first install: skills and commands are symlinks.

## Repo block

Add the block to the `AGENTS.md` of the repo (or subproject) that uses the workflow. It supplies
the project and its parameters; whether a session writes cards is decided per session.

```md
<!-- daridev:start -->
- odoo_project: acme-app
- odoo_stage_done: Sprint Complete
- card_tag: backend
- deploy_url: https://acme.example.com/health
<!-- daridev:end -->
```

- **Memory follows the code.** Each repo that owns code gets its own block and its own
  `docs/records/`. A product spanning repos keeps one spec per repo; the Odoo board is the
  cross-repo view.
- **The switch is per session, not the block.** `--odoo`/`--no-odoo` or your words decide it, a
  card reference decides it, `plan` with a one-liner is off without asking, and `plan` with
  nothing asks once (`Odoo this session? [y/N]`, default no). Every phase prints the mode first.
- The block is also the anchor: the nearest one wins. A subproject with its own block gets its own
  `docs/records/` and its own Odoo project.
- A block with no keys (just the two markers) is valid for a files-only repo.
- `odoo_project` must be the **exact** name in Odoo. Zero or two matches → the skill stops and
  lists the real ones.
- `card_tag` is the primary tag; `card_tag_extra` adds a second one when declared. Two system tags
  ride along: `agent` at creation, and `next:you` while the next open step is `[you]` — the only tag
  a later write may change. No other tag, and no other tag write. Create both tags once, with no
  project (global), before the first card; a tag scoped to another project is ignored, and the skill
  stops on 0 or 2+ matches.
- **One user, one card.** The MCP connection account is you: one Odoo account per developer, never
  shared. The card's assignee is you; a card owned by another developer keeps its owner. The
  assignee is never put in this block.
- `odoo_stage_done` is the validated column. Review moves an approved card there; `date_end` is
  stamped when archive closes the card as `1_done`; `pair`'s close sets the green dot without moving
  the card; archive closes a green card
  there, or closes a self-verified card you explicitly release (which lands there **without** the
  green dot). It must match exactly one stage inside the project. Archived cards (`1_done`) are
  hidden by the default board filter.
- The **sprint column** and the **in-progress column** need no key: they are the stages whose names
  match `Sprint Backlog` and `In Progress` (case-insensitive). Zero or two matches → the skill asks
  once.
- `deploy_url` is the campaign’s deploy signal: after pushing main it waits 100s and requests that
  URL four times. `deploy_expect` optionally names a commit marker the response must contain. If
  the key is missing, the campaign asks once at pre-flight and prints the line to add; `skip` means
  no deploy wait and the app root is probed.
- Existing `ai-daridev` blocks are read unchanged; unknown keys are ignored.

## Odoo MCP

The agent talks to Odoo through an MCP server. Any server that exposes `project.task` works; this
guide uses [`oconsole/odoo-mcp-server`](https://github.com/oconsole/odoo-mcp-server) (PyPI package
`odoo-simple-mcp`), the one the skills are tested against. It auto-detects the instance: classic
JSON-RPC on Odoo 17–18, the JSON-2 API on 19+, falling back to JSON-RPC when JSON-2 is unavailable.
This guide is tested on **Odoo 17–18**; the 19+ path is implemented but untested here.

### 1. uv

`uv` runs the server and provisions Python, so nothing else is needed.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh     # Linux/macOS → ~/.local/bin
uv --version
```

Windows: `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`, or
`winget install --id=astral-sh.uv -e` (binary in `%USERPROFILE%\.local\bin`, which must be on `PATH`).

macOS needs nothing else: the same `curl` line installs uv, and the bash wrapper runs under the
system bash.

### 2. The server — pick one path and stick to it

**Clone** — code from `main`. The clone is not idempotent: a re-run is a pull, not a second clone.

```bash
git clone https://github.com/oconsole/odoo-mcp-server ~/tools/odoo-mcp-server
```

**Package** — no clone; `uv` resolves the published wheel on every start.

```bash
uv tool run --from odoo-simple-mcp odoo-mcp-server
uvx --from odoo-simple-mcp odoo-mcp-server   # the same command, short form
```

Do not pin `@0.1.1`: the repo's `pyproject.toml` carries that version, but PyPI's latest release is
`0.1.0`, so the pin cannot resolve. The script in the clone and the published wheel are the same
file, so both paths give the same server. Never combine them — the command you register has to match
the path you installed.

### 3. Credentials in one 600 file

```bash
# ~/.config/odoo-mcp.env   → chmod 600
# ODOO_PASSWORD: your password, or an Odoo API key (keys work over RPC on 17–18).
# Keep comments on their own line — a trailing "# …" becomes part of the value.
ODOO_URL=https://odoo.example.com
ODOO_DB=your-database
ODOO_USER=your-login@example.com
ODOO_PASSWORD=
```

`ODOO_READONLY=true` makes the server read-only: `create`, `update`, `delete` and `execute` refuse
every call. Use it on browse-only machines.

A wrapper is the only place that knows where the server and its credentials live, so no agent config
holds a secret and a GUI-launched agent still works.

```bash
#!/usr/bin/env bash
# ~/tools/odoo-mcp-server/mcp.sh   → chmod 755
set -eu

ENVF="${ODOO_MCP_ENV:-$HOME/.config/odoo-mcp.env}"
[ -f "$ENVF" ] || { echo "missing $ENVF" >&2; exit 1; }

UV_BIN="${UV_BIN:-$HOME/.local/bin/uv}"
[ -x "$UV_BIN" ] || UV_BIN="$(command -v uv || true)"
[ -n "$UV_BIN" ] || { echo "uv not found (set UV_BIN)" >&2; exit 1; }

set -a
. "$ENVF"
set +a

exec "$UV_BIN" run --python 3.12 --script "$HOME/tools/odoo-mcp-server/odoo_mcp_server.py"
```

On the package path, the last line becomes
`exec "$UV_BIN" tool run --from odoo-simple-mcp odoo-mcp-server`.

**Odoo side, once per developer.** Use your own account — one per developer, never a shared login.
Preferences → Account Security → New API Key; use the key as `ODOO_PASSWORD`. Keep **Project /
Administrator** and **Timesheets**. **Technical Features** is needed only by the metadata tools
(`odoo_model_info`, `odoo_get_view`, `odoo_modify_action`); core project/task work does not need it.

### 4. Register the wrapper

Five clients are covered. Every one needs the **absolute** path: clients spawn the command from the
project directory, so a relative path breaks.

**OpenCode** — `~/.config/opencode/opencode.json`, under `mcp.servers`:

```json
"odoo": { "type": "local", "command": ["/absolute/path/mcp.sh"], "disabled": false }
```

V2 groups servers under `mcp.servers` and inverts the old `enabled` into `disabled`. An `"enabled"`
key inside a `mcp.servers` entry is silently ignored — no error, no warning, and the server stays
enabled. Permissions are an array of rules, evaluated in order with the last match winning and `ask`
as the default:

```json
"permissions": [
  { "action": "odoo_odoo_create", "resource": "*", "effect": "allow" },
  { "action": "odoo_odoo_delete", "resource": "*", "effect": "ask" }
]
```

**Claude Code** — `claude mcp add --scope user odoo -- /absolute/path/mcp.sh`. The `--` keeps the
server's own flags out of Claude's parser; stdio is the default transport, so no `type` is needed.

**Codex** — `codex mcp add odoo -- /absolute/path/mcp.sh`, which writes `~/.codex/config.toml`:

```toml
[mcp_servers.odoo]
command = "/absolute/path/mcp.sh"
```

**Gemini** — `gemini mcp add -s user odoo /absolute/path/mcp.sh`. The scope matters: the default is
`project`, which registers the server for one repository only. It writes `~/.gemini/settings.json`:

```json
"mcpServers": { "odoo": { "command": "/absolute/path/mcp.sh" } }
```

**Windsurf** — `~/.codeium/windsurf/mcp_config.json`:

```json
"mcpServers": { "odoo": { "command": "/absolute/path/mcp.sh" } }
```

### 5. Verify

Call a read tool in a **new session**: `odoo_connection_info` (URL, database, user, version, uid),
then a small `odoo_search_count` on `project.task`. Do not gate on `opencode mcp list`: it reports
the MCP runtime of the current directory, not the configuration. A cold directory prints
"No MCP servers configured" while the servers work, a standalone/private server always prints it,
and the exit code is `0` either way.

### 6. What the server exposes

Fifteen tools: `odoo_search_read`, `odoo_search_count`, `odoo_export`, `odoo_create`, `odoo_update`,
`odoo_delete`, `odoo_execute`, `odoo_list_models`, `odoo_get_fields`, `odoo_doctor`,
`odoo_model_info`, `odoo_set_default`, `odoo_get_view`, `odoo_modify_action`,
`odoo_connection_info`. There is no `odoo_search` — reads go through `odoo_search_read`.

Clients prefix the tools with the server name, hence `odoo_odoo_create`; a permission rule matches
that full name. Pass `limit`/`offset` to `odoo_search_read` on large tables — `project.task` can hold
tens of thousands of rows.

### 7. Windows

Three routes, in order of support.

1. **WSL (recommended).** Run the agent inside WSL and follow §1–§5 verbatim: bash, `~/.local/bin`,
   the wrapper and `~/.config/odoo-mcp.env` all behave as on Linux, and Odoo is reached over the
   network.
2. **Native, no wrapper.** Native Windows cannot execute a bash script, so put the four variables in
   the agent's own MCP entry — `environment` on OpenCode, `env` on the others — and register
   `["uv", "run", "--python", "3.12", "--script", "C:/Users/<you>/tools/odoo-mcp-server/odoo_mcp_server.py"]`.
   Use forward slashes. This works, but the credentials then live in the config; that is the reason
   route 1 exists.
3. **Native with a PowerShell equivalent** of the wrapper (untested here):

   ```powershell
   # ~/tools/odoo-mcp-server/mcp.ps1
   $ErrorActionPreference = 'Stop'
   $envf = if ($env:ODOO_MCP_ENV) { $env:ODOO_MCP_ENV } else { "$HOME\.config\odoo-mcp.env" }
   if (-not (Test-Path $envf)) { Write-Error "missing $envf"; exit 1 }
   Get-Content $envf | Where-Object { $_ -match '^\s*[^#].*=' } | ForEach-Object {
     $k, $v = ($_ -replace '\s+#.*$', '') -split '=', 2
     Set-Item -Path "env:$($k.Trim())" -Value $v.Trim()
   }
   & uv run --python 3.12 --script "$HOME/tools/odoo-mcp-server/odoo_mcp_server.py"
   ```

   Register the command as
   `["powershell.exe", "-NoProfile", "-File", "C:/Users/<you>/tools/odoo-mcp-server/mcp.ps1"]`.

### 8. Troubleshooting

| Symptom | Fix |
|---|---|
| `MCP error -32000: Connection closed` | the `ODOO_*` variables were not visible to the process. Run the wrapper by hand with closed stdin: it prints `Set ODOO_URL, ODOO_DB, and ODOO_USER environment variables.` and `Also set ODOO_PASSWORD (v17-18) or ODOO_API_KEY (v19+).` on stderr and exits `1` before the server starts. |
| First start takes 1–2 minutes | uv is downloading Python and `fastmcp`/`httpx`; later starts are cached. |
| `odoo_model_info`, `odoo_get_view`, `odoo_modify_action` fail | the Odoo user lacks **Technical Features**, which those tools need (`ir.model`, `ir.ui.view`, `ir.actions`). Core project/task CRUD works without it. |
| Auth fails after rotating a password or API key | update `~/.config/odoo-mcp.env` on every machine and restart the agent. |
| `git clone` says the destination already exists | the clone is not idempotent: `git -C ~/tools/odoo-mcp-server pull` instead. |
| Reads work, every write is refused | `ODOO_READONLY=true` is set. |


## Permissions

A plan creates one card and up to seven subtasks, so a per-call `ask` policy means up to eight
prompts. If that is noise, allow `odoo_create` and keep `odoo_update` and `odoo_delete` on `ask`.
The per-phase gate is already the approval, but the client may still prompt. Evidence adds one
`ir.attachment` create and one `odoo_update` call per visual step — the gallery on the card plus
the step's state — so with `odoo_update` on `ask` plan for two prompts per step. Cap: screenshot
≤500 KB. Redact secrets and mask client data before upload. The skills never delete or
bulk-update.

`/daridev-campaign` cannot wait on a prompt, so it needs `odoo_create` and `odoo_update` on
`allow`; keep `odoo_delete` and `odoo_execute` on `ask`, the campaign never uses them.

## Windows

Use WSL and run `./scripts/install.sh`. Without WSL, copy `skills/*` into your agent’s skills
directory and `commands/*.md` into `~/.config/opencode/commands` by hand; the skills have no
dependencies. The Odoo MCP wrapper is bash, so native Windows needs one of the routes in
[§Odoo MCP → Windows](#7-windows).

## Teammates

1. Clone the installer repo and run `./scripts/install.sh`.
2. Clone the project. Its `AGENTS.md` block is committed, so the project config is already there.
3. With Odoo: your own Odoo account in your own `~/.config/odoo-mcp.env` (§Odoo MCP) — one account
   per developer, never shared. Nothing else to configure.
4. No Engram, no preflight. Open the agent in the repo and use a command.

Without Odoo credentials the skills print the manual checklist and still write the files; captures
land in `docs/records/evidence/` instead of an attachment. A teammate with MCP reads the card
directly; without MCP, they paste the card text and the skill works on that. Without MCP they also
paste the screenshots into the card’s `Evidence (daridev)` section — the label is printed by
`pair` — or send the files to the reviewer if they cannot edit the card.

## Upgrading to one Odoo identity

One account per developer. The old agent accounts are retired; every card is owned by a person.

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

## Existing repos

- `docs/ai-daridev/` is read in place and the skill prints a one-line hint:
  `git mv docs/ai-daridev docs/records`. If `docs/records/` already exists, stop and ask; never
  merge two memories.
- Old blocks (`ai-daridev:start`), old slugs (`ai-daridev: story/<slug>`, `engram:`) and old
  `Review (ai-daridev)` headings are read; new writes use the new names.
- `decisions.md` is retired and read-only. The first ADR freezes it: `mkdir -p docs/decisions` and
  `git mv` it to `docs/decisions/legacy-decisions.md` (skip when that file already exists).
- ADRs are `docs/decisions/NNNN-<slug>.md`, numbered per repo from `0001`, next = highest existing
  + 1; `archive` writes one only when you approve it at the close gate.
- The first skill that writes asks once about folding an existing `openspec/` into the memory;
  the originals stay as history. `docs/decisions/` is already the home for decisions and is never
  folded.
- The memory is created by the write that needs it: `pair` creates `docs/records/`, `spec.md` and
  `evidence/.gitignore`; `archive` creates `log.md`. No empty stubs.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `/daridev-plan` missing in OpenCode | run `./scripts/install.sh`; commands live in `~/.config/opencode/commands` |
| Two command sets after upgrading | re-run `./scripts/install.sh`; it removes `ai-daridev-*` links |
| The agent says the Odoo project has 0 or 2 matches | make `odoo_project` match exactly one project |
| No cards are created | the session is off — say `--odoo`; or the block has no `odoo_project`, or MCP is not registered |
| A card assigns the wrong person | it is owned by another uid — the skill reports it and never steals; reassign it by hand |
| No `Identity:` line | Odoo is off, or the server exposes no uid — the skill asks once |
| Evidence is not on the step | the session was chat-only, or the upload failed; the file is under `docs/records/evidence/`, and a no-MCP teammate pastes it into the card gallery |
| `docs/records/evidence/` shows in `git status` | commit its `.gitignore` (`*` and `!.gitignore`); the images stay untracked |
| `spec.md` or `log.md` missing | the write that needs it creates it: `pair` for the spec and the evidence folder, `archive` for the log |
| A refined card stays in Backlog | the project has no `Sprint Backlog` stage, or the card was not in the backlog stage |
| Files land in the wrong repo | a parent `AGENTS.md` has the block; add one where you want the root |
