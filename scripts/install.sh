#!/usr/bin/env bash
# daridev installer: link the skills and the OpenCode commands, remove the old ai-daridev links,
# migrate the global blocks, and optionally cap the Odoo MCP. Usage: ./scripts/install.sh
# [--check] [--mcp [clone]]
set -euo pipefail

FORK="$(cd "$(dirname "$0")/.." && pwd)"
SKILLS_DIR="$HOME/.agents/skills"
CMD_DIR="$HOME/.config/opencode/commands"
MCP_DIR="${ODOO_MCP_DIR:-$HOME/tools/odoo-mcp-server}"
MCP_PATCH="$FORK/scripts/odoo-mcp-cap.patch"
AGENT_HOMES=(
  "$HOME/.claude"
  "$HOME/.codex"
  "$HOME/.gemini"
  "$HOME/.continue"
  "$HOME/.codeium/windsurf"
  "$HOME/.kiro"
  "$HOME/.config/devin"
)
INSTRUCTIONS=(
  "$HOME/.config/opencode/AGENTS.md"
  "$HOME/.claude/CLAUDE.md"
  "$HOME/.gemini/GEMINI.md"
  "$HOME/.codex/AGENTS.md"
)
BLOCK='<!-- daridev -->
Work is tracked with the `daridev` skills, invoked manually: plan → pair → review → archive.
Every phase close ends with the `daridev-status` block; when I ask for the status, what is left, or
whether we can close, load `daridev-status` and follow it.
The repo root is the nearest `AGENTS.md` holding a `daridev:start` block. Move a card only where a
phase says it may, in the same write as its state; assignees are derived and reported, not asked.
Only
`/daridev-archive` sets a card `1_done` or writes `docs/records/log.md`; it never sets the green
dot. Never set `1_canceled` unless I ask.
Repo memory lives in `docs/records/`. A turn that ends with changes it made offers one commit through
the question tool — branch, explicit paths and the message above it: `Commit these N files on
<branch>?` → `Commit and push` (recommended) · `Commit, no push` · `Leave it`. Esc is Leave it, a
decline is not re-asked, and yes is the explicit request `git-workflow` needs. The campaign scheduler
commits on its own; no offer there.
Lasting decisions are ADRs in `docs/decisions/NNNN-<slug>.md`, written by archive when I approve.
<!-- daridev -->'
TOKENS_BLOCK='<!-- tokens -->
Context is re-sent every turn: whatever enters the conversation is paid again in every later turn.
- Commands that print a lot — builds, suites, logs — write to a file:
  `cmd > /tmp/opencode/<name>.log 2>&1`, then read it with `grep -nE "error|failed"` or `tail`.
  Never paste a build into the chat. One full build or suite per task; the `check:` of each step
  still runs every time, because the saving is the redundant full build, never a verification.
- Find before you read: `grep -n` locates the lines, then read the range. Read a file whole when the
  whole file is the object.
- A broad search — many files, web research, a large listing — goes to a subagent, so its tool noise
  dies with it.
- Long work: one card per session, closed when the card closes; compact or start a new session at
  ~40 replies or ~120k of context. Never interrupt a running job to compact: a batch keeps its
  session and compacts between cards, and an in-flight render, migration or deploy is never cut.
- A skill loads once per session; do not reload one already in the conversation.
<!-- tokens -->'
BLOCKS=("$BLOCK" "$TOKENS_BLOCK")
PATTERNS=('<!-- (ai-daridev|daridev) -->' '<!-- tokens -->')
LABELS=('daridev' 'tokens')

say() { printf '%s\n' "$*"; }
die() { printf 'error: %s\n' "$*" >&2; exit 1; }

[ -d "$FORK/skills" ] || die "no skills/ in $FORK"
IDS=()
for d in "$FORK"/skills/*/; do
  [ -d "$d" ] && IDS+=("$(basename "$d")")
done
[ "${#IDS[@]}" -gt 0 ] || die "no skills found in $FORK/skills"

targets=("$SKILLS_DIR")
for a in "${AGENT_HOMES[@]}"; do
  [ -d "$a" ] && targets+=("$a/skills")
done

migrate_block() {
  local file="$1" block="$2" pat="$3" label="$4" tmp n dir
  dir="$(dirname "$file")"
  [ -d "$dir" ] || return 0
  if [ -f "$file" ] && grep -q '\.agents/AGENTS\.md' "$file"; then
    say "skip $file ($label, hub imported)"
    return 0
  fi
  if [ ! -f "$file" ]; then
    printf '%s\n' "$block" > "$file"
    say "block $file ($label, created)"
    return 0
  fi
  n="$(grep -cE "$pat" "$file" || true)"
  if [ "$n" -eq 0 ]; then
    printf '\n%s\n' "$block" >> "$file"
    say "block $file ($label, appended)"
    return 0
  fi
  if [ "$n" -lt 2 ]; then say "skip $file ($label, single marker)"; return 0; fi
  tmp="$(mktemp)"
  awk -v block="$block" -v pat="$pat" '
    $0 ~ pat {
      n++
      if (n == 1) { print block; skip = 1 }
      else if (n == 2) { skip = 0 }
      next
    }
    skip { next }
    { print }
  ' "$file" > "$tmp"
  if cmp -s "$file" "$tmp"; then
    rm -f "$tmp"
    say "ok    $file ($label)"
    return 0
  fi
  cp -p "$file" "$file.bak.$(date +%Y%m%d%H%M%S)"
  mv "$tmp" "$file"
  say "block $file ($label)"
}

remove_legacy() {
  local t f
  for t in "${targets[@]}"; do
    for f in "$t"/ai-daridev-*; do
      [ -e "$f" ] || [ -L "$f" ] || continue
      if [ -L "$f" ]; then
        rm -f "$f"
        say "removed legacy skill link: $f"
      else
        say "skip legacy directory (not a link): $f"
      fi
    done
  done
  for f in "$CMD_DIR"/ai-daridev-*.md; do
    [ -e "$f" ] || [ -L "$f" ] || continue
    if [ -L "$f" ]; then
      rm -f "$f"
      say "removed legacy command link: $f"
    else
      say "skip legacy command (not a link): $f"
    fi
  done
  for f in "$HOME/.config/opencode/skills"/ai-daridev-*; do
    [ -e "$f" ] || [ -L "$f" ] || continue
    rm -rf "$f"
    say "removed legacy shadow copy: $f"
  done
}

check() {
  local rc=0 t id f n found i pat label
  for t in "${targets[@]}"; do
    for id in "${IDS[@]}"; do
      if [ -e "$t/$id/SKILL.md" ]; then say "ok    $t/$id"; else say "MISS  $t/$id"; rc=1; fi
    done
    for f in "$t"/ai-daridev-*; do
      [ -e "$f" ] || [ -L "$f" ] || continue
      say "STALE legacy skill $f"; rc=1
    done
  done
  for f in "$FORK"/commands/*.md; do
    n="$(basename "$f")"
    if [ -e "$CMD_DIR/$n" ]; then say "ok    $CMD_DIR/$n"; else say "MISS  $CMD_DIR/$n"; rc=1; fi
  done
  for f in "$CMD_DIR"/ai-daridev-*.md; do
    [ -e "$f" ] || [ -L "$f" ] || continue
    say "STALE legacy command $f"; rc=1
  done
  for f in "${INSTRUCTIONS[@]}"; do
    if [ ! -d "$(dirname "$f")" ]; then
      say "skip  block $f (agent home absent)"
      continue
    fi
    if [ ! -f "$f" ]; then
      say "MISS  block $f"
      rc=1
      continue
    fi
    for i in "${!BLOCKS[@]}"; do
      pat="${PATTERNS[$i]}"
      label="${LABELS[$i]}"
      hub="$HOME/.agents/AGENTS.md"
      hub_markers=0
      [ -f "$hub" ] && hub_markers="$(grep -cE "$pat" "$hub" || true)"
      hub_ok=0
      if grep -q '\.agents/AGENTS\.md' "$f" && [ "${hub_markers:-0}" -ge 2 ]; then hub_ok=1; fi
      n="$(grep -cE "$pat" "$f" || true)"
      if [ "$n" -lt 2 ]; then
        if [ "$hub_ok" = 1 ]; then
          say "ok    $f ($label, hub imported)"
        else
          say "STALE block $f ($label, no marker pair)"
          rc=1
        fi
        continue
      fi
      found="$(awk -v pat="$pat" '$0 ~ pat { n++; if (n == 1) { print; next } else if (n == 2) { print; exit } } n == 1 { print }' "$f")"
      if [ "$found" = "${BLOCKS[$i]}" ]; then
        say "ok    block $f ($label)"
      elif [ "$hub_ok" = 1 ]; then
        say "ok    $f ($label, hub imported)"
      else
        say "STALE block $f ($label)"
        rc=1
      fi
    done
  done
  command -v playwright-cli >/dev/null 2>&1 || say "warn  playwright-cli missing (visual evidence capture)"
  command -v node >/dev/null 2>&1 || say "warn  node missing (visual evidence capture)"
  say "fork  $(git -C "$FORK" rev-parse --short HEAD 2>/dev/null || echo unknown)  $FORK"
  return $rc
}

apply_mcp() {
  local target="${1:-$MCP_DIR}" server
  [ -f "$MCP_PATCH" ] || die "no patch at $MCP_PATCH"
  [ -d "$target/.git" ] || die "no git clone at $target (set ODOO_MCP_DIR or pass the path)"
  server="$target/odoo_mcp_server.py"
  [ -f "$server" ] || die "no odoo_mcp_server.py in $target"
  if grep -q 'CAP_CHARS' "$server"; then
    say "ok    cap already applied in $target"
    return 0
  fi
  if ! git -C "$target" apply --check "$MCP_PATCH" 2>/dev/null; then
    die "the patch does not apply to $target: upstream moved, leave it unpatched or open the PR"
  fi
  git -C "$target" apply "$MCP_PATCH" || die "git apply failed in $target"
  grep -q 'CAP_CHARS' "$server" || die "applied, but CAP_CHARS is missing: review $target"
  say "cap   applied in $target"
  say "restart the agent to load it: opencode service restart"
}

if [ "${1:-}" = "--check" ]; then
  check
  exit $?
fi

if [ "${1:-}" = "--mcp" ]; then
  apply_mcp "${2:-}"
  exit 0
fi

remove_legacy

# 1. skills into ~/.agents/skills and every installed agent
for t in "${targets[@]}"; do mkdir -p "$t"; done
for id in "${IDS[@]}"; do
  for t in "${targets[@]}"; do
    dst="$t/$id"
    if [ -e "$dst" ] && [ ! -L "$dst" ]; then rm -rf "$dst"; fi
    ln -sfn "$FORK/skills/$id" "$dst"
  done
done
say "skills: linked ${#IDS[@]} into ${#targets[@]} directories"

# 2. OpenCode prefers ~/.config/opencode/skills, so a copy there would shadow the link
for id in "${IDS[@]}"; do
  if [ -e "$HOME/.config/opencode/skills/$id" ] || [ -L "$HOME/.config/opencode/skills/$id" ]; then
    rm -rf "$HOME/.config/opencode/skills/$id"
    say "removed shadowing copy: ~/.config/opencode/skills/$id"
  fi
done

# 3. OpenCode commands (Claude Code and Codex invoke the skills directly)
mkdir -p "$CMD_DIR"
for src in "$FORK"/commands/*.md; do
  ln -sfn "$src" "$CMD_DIR/$(basename "$src")"
done
for link in "$CMD_DIR"/*.md; do
  [ -L "$link" ] || continue
  if [ ! -e "$link" ]; then rm -f "$link"; say "removed stale link: $link"; fi
done
say "commands: linked to $CMD_DIR"

# 4. global instruction blocks
for f in "${INSTRUCTIONS[@]}"; do
  for i in "${!BLOCKS[@]}"; do
    migrate_block "$f" "${BLOCKS[$i]}" "${PATTERNS[$i]}" "${LABELS[$i]}"
  done
done

# 5. MCP
say ""
say "Odoo MCP setup: docs/odoo.md#install-the-mcp"
say "  Cap the record reads at 30k chars: $FORK/scripts/install.sh --mcp [clone]"
say "  OpenCode  ~/.config/opencode/opencode.json, under mcp.servers:"
say '    "odoo": { "type": "local", "command": ["/absolute/path/mcp.sh"], "disabled": false }'
say ""
say "Create the tags 'agent' and 'next:you' once, with no project (global)."
say ""
say "Then run: $FORK/scripts/install.sh --check"
