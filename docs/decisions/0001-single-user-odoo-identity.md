# 0001 — One Odoo identity per developer

- **Status:** accepted
- **Date:** 2026-12-03
- **Deciders:** Dari

## Context

The daridev skills used two Odoo users per developer: a dedicated agent account for the MCP
connection and the developer's own account for the manual half of a `[you]` step. The card carried
both while the next open step was `[you]`, and every assignee write replaced the set.

That model gave per-write attribution in the chatter and a permission boundary: the MCP could never
act as the developer. It also cost a second licence seat per developer, kept two identities in
`.daridev.local` and the repo block, and made every handoff an assignee write.

## Decision

One Odoo account per developer, and that account is the MCP connection. The card's assignee is the
MCP uid, written at creation and when the card has none; a card owned by another uid keeps its owner
and is reported as `owned by uid <n>`.

The two identities become two system tags:

- `agent` — added at creation by plan, never removed.
- `next:you` — present exactly while the next open step is `[you]`; the only tag a later write may
  change, and only in the same call as the write that changes the next open step.

The allowed tag set on a card is `card_tag`, `card_tag_extra`, `agent` and `next:you`. No other tag
is added or rewritten. `.daridev.local`, `odoo_assignee_uid`, `odoo_assignee_manual_uid` and
`odoo_assignee_manual_name` are retired.

Because Odoo clears `date_end` on any write that sets a non-done state, `review` writes the validated
move without `date_end`; `archive` stamps it when the card reaches `1_done`.

## Consequences

- No per-write attribution. The `agent` tag marks cards the agent created; it does not say which
  field the agent changed. Old cards keep the agent account as their chatter author.
- The MCP runs with the developer's full Odoo rights. The model allowlist in the skills is a
  promise, not a permission; no wrapper guard was added.
- Agent accounts are deactivated, never deleted, so the chatter keeps their authorship.
- Subtask assignees are never written; Odoo may default them to the creator, and nothing reads them.
- One fewer Odoo seat and credential per developer; one account to migrate per machine.

## Migration

1. Create `agent` and `next:you` once, global (no project).
2. Reassign every open card from the agent uid to the developer uid; archived cards keep their
   author.
3. Delete the retired keys from every `AGENTS.md` block and delete every `.daridev.local`.
4. Point `~/.config/odoo-mcp.env` at the developer's login and restart the MCP.
5. Deactivate the agent accounts in Odoo.

## Alternatives considered

- **Keep two users** — rejected: the second seat and the assignee churn were the problem.
- **One shared agent account** — rejected: the chatter stops being an audit trail.
- **Enforce an allowlist in the MCP wrapper** — deferred: it is the only real boundary now that the
  MCP acts as the developer, but it lives outside the skills and was not built in this change.
