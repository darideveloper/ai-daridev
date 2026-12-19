# Tokens

Audience: anyone running daridev sessions, and whoever maintains the installer.
Last verified: 2026-12-08

## Why this page exists

The agent re-sends the whole conversation on every turn, so a session costs roughly
**turns × everything accumulated**. Nothing gets cheaper later: every tool output that enters the
chat is paid again in each following turn.

Measured on this machine over seven days: 133 root sessions spent **1.72 B tokens**, the largest
session **171.9 M over 597 turns**, and the first turn of a long session already carries
**13,940 tokens** before any work starts. One unshaped read of `project.task` — no `fields`, default
limit — returns **67,473 characters**, about 17 k tokens, re-paid in every later turn.

Three levers, in order of effect: what enters the context, how often it repeats, and how long the
session runs.

## What the installer writes

`./scripts/install.sh` keeps two independent marker pairs in `~/.config/opencode/AGENTS.md` and in
the Claude, Gemini and Codex instruction files whose home exists:

- `<!-- daridev -->` — the workflow contract (cards, commits, ADRs).
- `<!-- tokens -->` — the rules below. `./scripts/install.sh --check` reports each pair separately,
  so editing one never hides drift in the other.

### Output

Commands that print a lot — builds, test suites, logs — write to a file
(`cmd > /tmp/opencode/<name>.log 2>&1`) and are read with `grep -nE "error|failed"` or `tail`. A
build is never pasted into the chat. One full build or suite per task; the `check:` of each step
still runs every time, because the saving is the redundant full build, never a verification.

### Reading

Find before you read: `grep -n` locates the lines, then read the range. A file is read whole when the
whole file is the object. A broad search — many files, web research, a large listing — goes to a
subagent, so its tool noise dies with it.

The Odoo read contract lives in the Reads section of `skills/daridev-odoo/SKILL.md`: `fields`, `order` and `limit`
on every read, 20 rows by default and 50 only with three fields or fewer, `description` only for one
card by `id`, `odoo_export` only on request. [Odoo](odoo.md#reads) states the same contract for
people.

### Sessions

One card per session, closed when the card closes; compact or start a new session at about 40 replies
or 120 k of context. A running job is never interrupted to compact: a campaign keeps its batch
session and compacts between cards, and an in-flight render, migration or deploy is never cut. A
skill loads once per session; one already in the conversation is not reloaded.

## Measuring

```bash
./scripts/token-audit.py                       # top sessions, last 168 h
./scripts/token-audit.py --by-project
./scripts/token-audit.py --tools               # output size × the turns that re-send it
./scripts/token-audit.py --hours 24 --top 10 --json
```

It reads `~/.local/share/opencode/v2/opencode.db` read-only. OpenCode v1 keeps no per-session
tokens, so the script refuses a v1 database instead of printing zeros. `--tools` covers the top
sessions of the window, which is where the weight is; its `weighted` column is output size times the
later turns that re-pay it.

### Baseline — 168 h, 2026-12-08

| Project | Sessions | Tokens |
|---|---:|---:|
| alexa-tarot | 21 | 722.3 M |
| daridev | 56 | 401.0 M |
| content-os | 11 | 167.3 M |
| despachocontable | 14 | 185.4 M |
| moon-tracker | 8 | 105.7 M |
| ai-daridev | 8 | 67.7 M |
| the rest | 15 | 69.7 M |

Tool output over the same window — 27.9 M characters in total. The weighted share is what each tool
costs once the later turns that re-send it are counted, over the twelve heaviest sessions:

| Tool | Characters, all sessions | Weighted share, top 12 |
|---|---:|---:|
| `shell` | 9.32 M (33.4 %) | 46.0 % |
| `read` | 6.34 M (22.7 %) | 25.5 % |
| `execute` (MCP calls included) | 5.11 M (18.3 %) | 16.9 % |
| `websearch` | 2.92 M (10.5 %) | 2.6 % |
| `webfetch` | 2.56 M (9.2 %) | 3.2 % |
| `skill` | 0.99 M (3.6 %) | 3.1 % |

Odoo is about **10 %** of that output: 2.7 M characters across 1,348 calls. The rest is shell, file
reads and web research, which is why the rules above are not Odoo-specific.

### Targets

- Odoo read output per session: under 30 k characters, from ~90 k before the contract.
- Builds pasted into the chat: 0.
- Skill reloads: at most one per skill per session.
- Tool output as a whole: falling, never accepted as a constant.

### Re-measure

Seven days after the change lands, run the same commands with the same window and compare:

```bash
./scripts/token-audit.py --hours 168 --by-project
./scripts/token-audit.py --hours 168 --tools
```

A rule that does not move these numbers is a rule to delete. The installer block is instruction, not
enforcement: the Odoo MCP server still answers an unshaped read with every field, so the contract
depends on the session reading it — see [Odoo → Reads](odoo.md#reads).
