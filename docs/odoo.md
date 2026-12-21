# Odoo

Audience: a developer or admin enabling the optional Odoo board.
Last verified: 2026-12-19

## Is Odoo for me?

Odoo is optional and chosen per session. A one-liner starts off; `--odoo` or a card reference turns
it on. With Odoo off, no cards are written and only the files are. With it on, a card carries the
plan, the subtasks and the evidence gallery.

## Prepare the board

Do this once per project:

- **Project.** The `odoo_project` value must match the project name exactly. Zero or two matches
  makes the skill stop and list the real ones.
- **Stages.** The board needs a backlog stage (lowest `sequence`), a stage whose name matches
  `Sprint Backlog`, one matching `In Progress` (both case-insensitive), and the validated column
  named by `odoo_stage_done`. Zero or two matches makes the skill ask once.
- **Tags.** Create `agent` and `next:you` once with no project (global). A card also carries
  `card_tag` and, when declared, `card_tag_extra`. A tag matches when its `project_ids` is empty or
  contains the project.
- **Users.** One Odoo account per developer, never shared. The MCP connection account is you, and
  the card’s assignee is that account.
- **Groups.** Keep **Project / Administrator** and **Timesheets**. **Technical Features** is needed
  only by the metadata tools (`odoo_model_info`, `odoo_get_view`, `odoo_modify_action`); core
  project and task work does not need it.
- **Board filter.** Archived cards (`1_done`) are hidden by the default filter.

## Config

The block lives in the repo’s `AGENTS.md`. It carries `odoo_project`, `odoo_stage_done`,
`card_tag`, `card_tag_extra`, `deploy_url`, `deploy_expect`, `dev_cmd` and `dev_url`. The last
two raise the worktree dev server of a `--human` campaign (without `dev_cmd` that mode stops in
pre-flight). The full matching rules, defaults
and campaign signal are in [Reference → Config](reference.md#config).

A marker-only block is valid for a files-only repo; the switch is per session, not in the block.

## Install the MCP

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

Do not pin `@0.1.1`: the repo’s `pyproject.toml` carries that version, but PyPI’s latest release is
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

A wrapper is the only place that knows where the server and its credentials live, so no agent
config holds a secret and a GUI-launched agent still works.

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
Administrator** and **Timesheets**. **Technical Features** is needed only by the metadata tools;
core project and task work does not need it.

### 4. Register the wrapper

Five clients are covered. Every one needs the **absolute** path: clients spawn the command from the
project directory, so a relative path breaks.

**OpenCode** — `~/.config/opencode/opencode.json`, under `mcp.servers`:

```json
"odoo": { "type": "local", "command": ["/absolute/path/mcp.sh"], "disabled": false }
```

V2 groups servers under `mcp.servers` and inverts the old `enabled` into `disabled`. An `"enabled"`
key inside a `mcp.servers` entry is silently ignored — no error, no warning, and the server stays
enabled. Permissions are an array of rules, evaluated in order with the last match winning and
`ask` as the default:

```json
"permissions": [
  { "action": "odoo_odoo_create", "resource": "*", "effect": "allow" },
  { "action": "odoo_odoo_delete", "resource": "*", "effect": "ask" }
]
```

**Claude Code** — `claude mcp add --scope user odoo -- /absolute/path/mcp.sh`. The `--` keeps the
server’s own flags out of Claude’s parser; stdio is the default transport, so no `type` is needed.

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

### Reads

Every read is shaped: `fields`, `order` and `limit`. The contract, with the fields each case needs,
lives in the Reads section of `skills/daridev-odoo/SKILL.md`; this section is the reason for it.

- 20 rows by default, 50 only with three fields or fewer.
- `description` only for one card, by `id`; never in a listing.
- `odoo_search_count` before paging, and pages walked with `offset`.
- `odoo_export` is not a read: only on request, with `fields` and `limit`.
- `odoo_connection_info` once per session.

The stock `oconsole/odoo-mcp-server` does not enforce this: an unshaped `odoo_search_read` of
`project.task` returns every field — 67,473 characters with the default limit — and `odoo_export`
returns 266,742 at `limit 50`. A clone can carry the cap, and this machine's does: `odoo_search_read`
and `odoo_export` stop at 30,000 characters (`ODOO_MCP_MAX_CHARS`), drop whole records and report
`truncated`, `returned` and `next_offset`, with FastMCP's response middleware as the absolute
ceiling. A fresh clone or the PyPI package does not have it, so a session there pays for an unshaped
read. The contract holds because the session reads it. [Tokens](tokens.md) carries the measurement
and the targets.

To put the cap on another machine, run it from that machine's clone:

```bash
./scripts/install.sh --mcp                        # ~/tools/odoo-mcp-server
./scripts/install.sh --mcp <path-to-clone>        # anywhere else, or set ODOO_MCP_DIR
opencode service restart
```

It applies `scripts/odoo-mcp-cap.patch`, refuses when the clone is not the version the patch was
written for, and reports `already applied` on a second run. It patches the working tree, not a
commit: a `git checkout` or a conflicting pull drops it, and `--mcp` re-applies it. By hand, the same
thing:

```bash
git -C ~/tools/odoo-mcp-server apply --check <path>/ai-daridev/scripts/odoo-mcp-cap.patch
git -C ~/tools/odoo-mcp-server apply <path>/ai-daridev/scripts/odoo-mcp-cap.patch
grep -q CAP_CHARS ~/tools/odoo-mcp-server/odoo_mcp_server.py && echo applied
```

The patch is against `oconsole/odoo-mcp-server` at `5763b26`. On a different upstream version it
fails cleanly instead of applying halfway, and then the clone is better left unpatched — the
contract still holds, it just stops being mechanical.

daridev uses a subset of these tools: the project models, `ir.attachment` read/create for evidence,
and `odoo_connection_info` for the identity line. It never uses `odoo_execute`, `odoo_model_info`,
`odoo_get_view`, `odoo_modify_action` or `odoo_set_default`.

### Windows

Three routes, in order of support.

1. **WSL (recommended).** Run the agent inside WSL and follow sections 1–5 verbatim: bash, `~/.local/bin`,
   the wrapper and `~/.config/odoo-mcp.env` all behave as on Linux, and Odoo is reached over the
   network.
2. **Native, no wrapper.** Native Windows cannot execute a bash script, so put the four variables in
   the agent’s own MCP entry — `environment` on OpenCode, `env` on the others — and register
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

More: [Troubleshooting](troubleshooting.md).

## Mode and identity

The switch is per session, not in the block. `--no-odoo` beats a card: off, and the card is
ignored in one line. Otherwise `--odoo`, a card reference or your words decide it. Every phase
prints `Odoo: on · <project>` or `Odoo: off · chat-only` first.

| Invocation | Default |
|---|---|
| `plan` with a pasted one-liner | off |
| `plan` with nothing | asks once, default no |
| `pair` with nothing | off, no question |
| `review` / `archive` bare | on; they list cards. Off needs a pasted card |
| `campaign` | on; no `odoo_project` stops in one line |

The second line of an on session is `Identity: <username> (uid <n>)`, from `odoo_connection_info`.
If the server exposes no uid, the skill asks once; it never guesses. With MCP unavailable, it
prints what it would write, continues in chat, and never invents an id.

One session, one card: the first card a writing phase names binds the session; a second card stops
in one line and sends you to a new chat, archived or not. `campaign`, read-only `status` and standalone `check` are the exceptions; `split` unbound ends
the chat there and bound stops like any writing phase, and off-mode slugs bind too. The contract
owns the exact line.

One account per developer: the card’s assignee is the MCP uid, written at creation and when the
card has none. A card owned by another person keeps its owner and is reported, never stolen.

## Stages and states

| Stage or state | Meaning |
|---|---|
| Backlog | the lowest `sequence` stage; new cards start here |
| Sprint Backlog | the refinement column; `plan` moves a card here, or to In Progress when the project has no sprint stage |
| In Progress | the claim; one card, one session |
| Validated (`odoo_stage_done`) | reviewed and finished; only `review` moves a card here |
| `1_done` | archived by `archive`; `date_end` is stamped |
| `1_canceled` | cancelled with your approval; never set silently |

The **green dot** is `state=03_approved` with the stage untouched. `pair` sets it at its close when
you accept; it means built, not reviewed. The **validated column** is what proves someone else
looked. `archive` closes a green card in the validated column, or a self-verified card you
explicitly release with **skip review** — that one lands in the validated column **without** the
green dot. Every manual `archive` confirms twice with the question tool before any write — a
dismissal is a no there, never the §Ask default — and `campaign`'s archive stays exempt under its
own gate. Every write gate in every phase works the same way: the options name the Odoo consequence
in plain words, a dismissal writes nothing, and the report prints one Odoo-not-updated line.

A move is one write: `stage_id` + `state` together, plus `date_end` only when the state is `1_done`.
`pair`’s close is the one state-only write.

## Tags and assignees

A card carries the resolved `card_tag` plus `card_tag_extra` when declared, plus at most two system
tags: `agent` at creation and `next:you` while the next open step is `[you]`. `next:you` is the only
tag a later write may change, and only in the same call as the write that changes the next open
step. A card with extra tags is reported, never silently rewritten.

The assignee is the MCP uid. A named person resolves exactly; a card owned by another uid keeps
that owner. No other tag or assignee is invented. The card is the only assignment surface: a
subtask never carries an assignee, and a create that would inherit one is written with an empty
list.

## The card description

The description has four live zones plus a legacy tail:

```
[plan]      <h1>, Problem, Done when, Out of scope, Touched, Steps
[review]    <h2>Review</h2> ...
[evidence]  <h2>Evidence</h2> ...
[frozen]    <p><em>daridev: card/<slug></em></p>
[legacy]    <h2>Evidence (ai-daridev)</h2> ...   (old cards)
```

The `Steps` block is one `<pre>` of markdown, so a copy keeps its shape. Every step line stays
`- [ ]`; the subtask state is the status. Subtasks mirror the step names, carry an empty description
and no assignee, and are hidden from the project view (`display_in_project=False`) — they track,
they are never a document. The description is the whole plan: a teammate without MCP copies it and
has every step, owner, check and file.

## Evidence

`pair` captures a visual step on the chosen surface, masks client data, and saves the file to temp
staging `/tmp/opencode/daridev-evidence/<date>-<slug>/pN-<step>.png`. With MCP it attaches
the image to the card and appends the gallery entry to `Evidence`, labelled
`pN "<step>" — [owner] · <surface>`; staging is never evidence and is discarded at `pair` Close
(`campaign`: per-card cleanup). Off (no MCP session) the temp file is the evidence: `pair` prints
its path and the upload instruction, and off `review`/`archive` validate the same-machine temp
files before discarding them. Older cards may carry suffixed `Review (daridev)` / `Evidence (daridev)` headings;
skills read them as the same sections and normalise to the plain headings on the next write.

Cap: 1600×1000 and 500 KB. Redact secrets and mask client data before upload. The image resolves
from `/web/image/{id}` and the attachment row on the card is verified before the step flips. Old
attachments stay as history; none are deleted.

A step is **visual** when it changes rendered output (template, CSS, component, admin UI, email,
PDF) or a `Done when` line names a surface a user sees. `plan` marks it `visual: yes` in `Steps`;
on an unmarked card the reader classifies by that definition and reports it. Every visual step
must be gallery-resolved or waived on-mode — `waived: <reason> — <who> <date>` under its label;
missing temp staging never blocks `review` or `archive` — and temp-backed off-mode, before `pair`
greens the card, for a `review` pass, and at `archive` (missing steps are drift there, archived
only on “archive anyway” and recorded in the log; off-mode temp files are discarded after off
`review`/`archive`). A campaign parks a bare visual step instead of
waiving it. Verification reads the `/web/image/{id}` rows named in the gallery, so re-capture
history cannot hide an older step’s image.

## Permissions

A plan creates one card and up to seven subtasks, so a per-call `ask` policy means up to eight
prompts. If that is noise, allow `odoo_create` and keep `odoo_update` and `odoo_delete` on `ask`.
The per-phase gate is already the approval, but the client may still prompt. Evidence adds one
`ir.attachment` create and one `odoo_update` call per visual step, so with `odoo_update` on `ask`
plan for two prompts per step.

`/daridev-campaign` cannot wait on a prompt, so it needs `odoo_create` and `odoo_update` on
`allow`; keep `odoo_delete` and `odoo_execute` on `ask`, the campaign never uses them. The MCP
account’s allowlist must include `ir.attachment` read/create only, scoped to `project.task`
attachments. The skills never delete or bulk-update.

## No-MCP path

Without Odoo credentials the skills print the manual checklist and still write the files; captures
land in `/tmp/opencode/daridev-evidence/` outside the repo instead of an attachment, are validated
locally on the same machine, and are discarded after off `review`/`archive`. A teammate with MCP reads the card
directly; without MCP, they paste the card text and the skill works on that. They also paste the
screenshots into the card’s `Evidence` section — the label is printed by `pair` — or send
the files to the reviewer if they cannot edit the card.

## Sources

- Upstream server: [`oconsole/odoo-mcp-server`](https://github.com/oconsole/odoo-mcp-server),
  PyPI `odoo-simple-mcp`.
- [ADR 0001 — single-user Odoo identity](decisions/0001-single-user-odoo-identity.md).
- The phase contract: `skills/daridev-odoo/SKILL.md`.
- [Reference → Config](reference.md#config) and [Workflow](workflow.md).
