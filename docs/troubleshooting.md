# Troubleshooting

Audience: anyone whose install, phase or card is not behaving.
Last verified: 2026-12-15

## Install

| Symptom | Fix |
|---|---|
| `/daridev-plan` missing in OpenCode | run `./scripts/install.sh`; commands live in `~/.config/opencode/commands` |
| Two command sets after upgrading | re-run `./scripts/install.sh`; it removes `ai-daridev-*` links |
| The global block is missing | re-run `./scripts/install.sh`; it creates `~/.config/opencode/AGENTS.md` and the other agent files whose home exists |
| `--check` reports `STALE block` | one of the marker pairs is present but its text is old; the message names it (`daridev` or `tokens`); re-run the installer |
| `--check` reports a missing block for an unused agent whose home exists | re-run the installer to create the block, or remove the unused agent home |
| Skills link but commands do not | OpenCode commands are the only wrappers installed; other agents invoke the skill directly |
| The clone was deleted | re-clone and re-run `./scripts/install.sh`; the skills are symlinks into the clone |

## Commands and agents

| Symptom | Fix |
|---|---|
| The agent does not invoke a skill | every skill sets `disable-model-invocation: true`; invoke it yourself or via the command wrapper |
| `/daridev-plan` works but `/daridev-pair` does not | check that the command file exists in `~/.config/opencode/commands`; re-run the installer |
| An agent is unverified | OpenCode is the verified client; Claude Code, Codex, Gemini, Continue, Windsurf, Kiro and Devin are documented but unverified |
| A skill prints a question and waits | use an agent with a question tool; without one, the skill prints numbered options and stops. Dismissed outcomes are per gate: write gates write nothing, selection makes no pick, information asks take their documented default |

## Odoo MCP

| Symptom | Fix |
|---|---|
| `MCP error -32000: Connection closed` | the `ODOO_*` variables were not visible to the process. Run the wrapper by hand with closed stdin: it prints `Set ODOO_URL, ODOO_DB, and ODOO_USER environment variables.` and `Also set ODOO_PASSWORD (v17-18) or ODOO_API_KEY (v19+).` on stderr and exits `1` before the server starts. |
| First start takes 1–2 minutes | uv is downloading Python and `fastmcp`/`httpx`; later starts are cached. |
| `odoo_model_info`, `odoo_get_view`, `odoo_modify_action` fail | the Odoo user lacks **Technical Features**, which those tools need (`ir.model`, `ir.ui.view`, `ir.actions`). Core project/task CRUD works without it. |
| Auth fails after rotating a password or API key | update `~/.config/odoo-mcp.env` on every machine and restart the agent. |
| `git clone` says the destination already exists | the clone is not idempotent: `git -C ~/tools/odoo-mcp-server pull` instead. |
| Reads work, every write is refused | `ODOO_READONLY=true` is set. |
| `opencode mcp list` prints “No MCP servers configured” | it reports the runtime of the current directory, not the config; verify with `odoo_connection_info` in a new session. |

Full setup: [Odoo](odoo.md).

## Cards and stages

| Symptom | Fix |
|---|---|
| The skill says the Odoo project has 0 or 2 matches | make `odoo_project` match exactly one project |
| No cards are created | the session is off — say `--odoo`; or the block has no `odoo_project`, or MCP is not registered |
| A card assigns the wrong person | it is owned by another uid — the skill reports it and never steals; reassign it by hand |
| No `Identity:` line | Odoo is off, MCP is unavailable, or the server exposes no uid — the skill asks once when the tool is missing |
| A refined card stays in Backlog | the project has no `Sprint Backlog` stage, or the card was not in the backlog stage |
| Files land in the wrong repo | a parent `AGENTS.md` has the block; add one where you want the root |
| A card is in the validated column without the green dot | it was closed with **skip review**; only `review` sets the green dot |
| Two sessions work the same card | the in-progress column is the claim; the second session stops and reloads |

## Evidence

| Symptom | Fix |
|---|---|
| Gallery image missing or unresolved on-mode | `pair` Close, `review` Pass and `archive` block on a bare visual step; capture and attach it (or hand the capture off as `[you]`), waive it with `waived: <reason> — <who> <date>`, or — at archive only — say “archive anyway” |
| Temp screenshot missing off-mode | Off-mode evidence is the same-machine temp file under `/tmp/opencode/daridev-evidence/`; re-capture it there or waive the step — at archive it is drift |
| Temp staging missing after `pair` Close on-mode | Expected: staging is discarded at Close and the card gallery is the record; missing staging never blocks `review` or `archive` |
| The screenshot is too large | capture at 1600×1000 and keep it under 500 KB; redact first, never after upload |
| The image does not render | the attachment must be on the card, `image/*`, with a non-zero size; verify the `/web/image/{id}` row |

## Worktree and status

| Symptom | Fix |
|---|---|
| `pair` asks “Worktree or current branch?” | answer for this session; a doc-only or read-only turn skips the question |
| A worktree is left after a merge | `git worktree remove <path>`, `git worktree prune`, `git branch -d <branch>` |
| `status` says `N behind (stale)` | it never fetches; run `git fetch` yourself and re-run |
| `status` shows `deployed —` | `deploy_url` is missing or the branch is unmerged |
| `status` shows `deployed ✗` | the probe failed or did not return the expected commit marker |

## Docs

| Symptom | Fix |
|---|---|
| A doc link is broken | run `./scripts/docs-check.sh`; it reports the file and target |
| A page contradicts another | the canonical home wins; the summary must link to it |
| A real host, DB or account appears | remove it and use `example.com`, `your-database`, `your-login@example.com`; run the secret scan |
| `spec.md` or `log.md` missing | the write that needs it creates it: `pair` for the spec and the evidence folder, `archive` for the log |

## Before asking

Collect:

- the mode line of the phase;
- the command and the exact error;
- `./scripts/install.sh --check` output;
- the card id and stage, when Odoo is on;
- the file path the phase named.

Then ask one question with that block.
