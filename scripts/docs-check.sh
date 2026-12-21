#!/usr/bin/env bash
# docs-check.sh: required files, file links, known anchors and a secret scan.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

rc=0
ok() { printf 'ok   %s\n' "$*"; }
fail() { printf 'FAIL %s\n' "$*"; rc=1; }

FILES=(
  README.md
  docs/README.md
  docs/getting-started.md
  docs/workflow.md
  docs/skills.md
  docs/campaign.md
  docs/status.md
  docs/odoo.md
  docs/reference.md
  docs/glossary.md
  docs/examples.md
  docs/troubleshooting.md
  docs/maintainers.md
)

for f in "${FILES[@]}"; do
  if [ -s "$f" ]; then ok "$f"; else fail "missing $f"; fi
done

for gone in docs/setup.md docs/superpowers temp.md; do
  if [ ! -e "$gone" ]; then ok "removed $gone"; else fail "still present $gone"; fi
done

grep -q '^## Quickstart' README.md || fail "README quickstart"
grep -q 'Last verified:' README.md || fail "README last verified"

slug() {
  tr '[:upper:]' '[:lower:]' \
    | sed -E 's/`//g; s/[^a-z0-9 -]//g; s/ /-/g; s/^-//; s/-$//'
}

check_file() {
  local f="$1" target frag path headings
  while IFS= read -r target; do
    case "$target" in http*|mailto:*|'#'*) continue ;; esac
    frag=""
    case "$target" in *'#'*) frag="${target#*#}"; target="${target%%#*}" ;; esac
    [ -z "$target" ] && continue
    path="$(dirname "$f")/$target"
    if [ ! -e "$path" ]; then
      fail "$f -> $target"
      continue
    fi
    if [ -n "$frag" ] && [ -f "$path" ]; then
      headings="$(grep -E '^#+ ' "$path" | sed -E 's/^#+ //' | while IFS= read -r h; do printf '%s\n' "$h" | slug; done)"
      printf '%s\n' "$headings" | grep -qx "$frag" || fail "$f -> $target#$frag"
    fi
  done < <(grep -oE '\]\([^)]*\)' "$f" | sed -E 's/^\]\((.*)\)$/\1/')
  ok "$f links"
}

for f in README.md docs/*.md; do check_file "$f"; done

PATTERNS='odoo\.apps\.darideveloper\.com|agent@darideveloper\.com|/home/daridev|ODOO_PASSWORD=[^[:space:]]|ODOO_API_KEY=[^[:space:]]|odoo_db|BEGIN [A-Z ]*PRIVATE KEY|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}'
if grep -RInE "$PATTERNS" README.md docs; then
  fail "secret scan"
else
  ok "secret scan"
fi

# Evidence contract: on-mode temp staging is never evidence; no canonical local copies in skills.
grep -qF "missing staging is never bare" skills/daridev-odoo/SKILL.md || fail "odoo evidence staging rule"
grep -qF "missing staging is never bare" skills/daridev-review/SKILL.md || fail "review evidence staging rule"
grep -qF "/tmp/opencode/daridev-evidence/<date>-<slug>/" skills/daridev-odoo/SKILL.md || fail "odoo evidence temp path"
if grep -q "docs/records/evidence" skills/*/SKILL.md; then fail "skills require canonical local evidence copies"; fi

# Gate contract: every write/selection gate binds the Ask section. Skill lines wrap
# mid-sentence, so flatten whitespace before matching the fragment each gate carries.
gate_fragment() {
  tr '\n' ' ' < "skills/$1/SKILL.md" | tr -s ' ' | grep -qF "$2" || fail "gate binding missing in $1 ($2)"
}
gate_fragment daridev-odoo "Odoo not updated"
gate_fragment daridev-plan "Show writes first"
gate_fragment daridev-pair "Leave for later"
gate_fragment daridev-review "Verdict only"
gate_fragment daridev-archive "Create follow-up card now"
gate_fragment daridev-status "no selection made"
gate_fragment daridev-campaign "returns the line only"

if [ "$rc" -eq 0 ]; then
  printf 'docs: ok\n'
else
  printf 'docs: FAIL\n'
fi
exit "$rc"
