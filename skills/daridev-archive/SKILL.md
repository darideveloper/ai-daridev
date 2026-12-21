---
name: daridev-archive
description: Closes a finished card — green and validated, or self-verified with an explicit skip — appends a 4-line log, and proposes an ADR for a lasting decision. Never sets the green dot, never cancels, never invents a retro.
disable-model-invocation: true
---

# Archive

Close work that is already finished. The card and the files are the record.

**Mode first.** A card/slug means on; `--no-odoo` beats it; bare archive lists green cards in the
validated column, so on; off needs a slug or a pasted brief. Report it as the literal first line,
nothing before it: `Odoo: on · <project> · card #<id> "<name>"` or `Odoo: off · chat-only`.

Before the first write, read `../daridev-odoo/SKILL.md`: it owns the root memory and, on Odoo,
mode, stages, moves, assignees and the close variants. Never restate it.

## Steps

1. Load the card (`name`, `stage_id`, `state`, `user_ids`, children, `depend_on_ids`,
   `dependent_ids`, `date_end`, `write_date`), plus its `description` (the one-card, limit-1 read
   in the Reads section of `../daridev-odoo/SKILL.md`) for the evidence gate, or the pasted brief. Read `docs/records/spec.md` (or
   `docs/ai-daridev/`) and the related ADRs (`rg docs/decisions/ 2>/dev/null`, or the legacy
   `docs/ai-daridev/decisions.md`, read-only).
2. **Gate.** Every step must be `1_done`/`1_canceled`. On, every visual step (marked, or
   classified per the Evidence section of `../daridev-odoo/SKILL.md`) must also be gallery-resolved or waived —
   verify by the gallery `/web/image/{id}` ids (the Evidence section); a bare step is drift (step 3),
   `1_canceled` exempt. Off, every visual step's temp file exists with a matching label
   (the Evidence section); missing is drift. Then:
   - card in `odoo_stage_done` and green → close applied after step 5: `state=1_done`, `date_end` if
     empty, `next:you` cleared;
   - card in an active column, all steps closed, and I say **skip review** → close applied after step 5, one write:
     `stage_id=odoo_stage_done`, `state=1_done`, `date_end`, `next:you` cleared. **No green dot.**
     Skip review only when the Done-when were probed on the accepted surface. A card proven only
     locally goes through review, which greens it and records `surface: local — prod unproven`.

   Step 2 decides eligibility only; nothing is written until step 5 passes. Refuse an open step, a
   cancelled card, an archived card, another project. List what frees and
   what stays blocked.
3. Drift: a behaviour change with no spec sentence, or a bare visual step, is listed; continuing past
   drift takes the **Archive anyway** option at Q1 below (without the question tool: only on the
   explicit words "archive anyway" in chat).
4. **Decision.** Ask once with the question tool (the Ask section of `../daridev-odoo/SKILL.md`)
   `Lasting decision on this card? [y/N]`. Yes → propose the ADR at the
   close, before the log: `docs/decisions/NNNN-<slug>.md` (next = highest existing + 1, `0001` when
   none), ≤15 lines: `# <title>`, `Decided: <date>`, `Because:`, `Alternatives:`, `Consequence:`.
   On approval record it for step 5's Q2 and write it (with the legacy freeze) only after step 5
   passes; on refusal the log gets no `Decided:` line. Never append to a legacy
   `decisions.md` — freeze it per `../daridev-odoo/SKILL.md` first.
5. **Double verification.** Ask twice with the question tool (the Ask section of `../daridev-odoo/SKILL.md`), after
   the gates, the drift word and the ADR answer, and before any write — `1_done`, `date_end`, the log,
   an ADR, the commit offer:
   - Q1: `Archive #<id> "<name>"?` with **Archive (Recommended) / Cancel**, plus — only when it
     applies — **Archive skipping review** (an active-column card on step 2's skip-review path) or
     **Archive anyway** (drift listed at step 3) as options. Off: the slug or brief name, same
     options minus the Odoo writes.
   - Q2: `Confirm: <on: 1_done + date_end <date> | off: no card write> · log.md 4 lines · review
     <pass <date> | skipped — proof <probe> | none> · evidence <N/M attached · K waived | temp N/M> ·
     ADR <path | none> · drift <archive anyway | none>.`
   Without the question tool, print Q1 and Q2 and stop: two explicit yeses in chat are required, and
   print-and-stop or silence is a no. A no or a dismissed question at either ask stops with zero
   writes and prints the
   ready-to-archive packet (closed steps, the review verdict or the skip-review proof, the evidence
   state, the branch and any uncommitted paths); a dismissal is a no here, never the Ask section's
   default. The
   gate covers every manual archive — normal, `skip review`, `archive anyway`, off-mode — and never
   campaign's archive, whose gate already authorizes it. Only after both yeses: apply the step-2
   close and write an approved ADR with its freeze; then step 6.
6. **Log** — create the log in the memory root (`docs/records/log.md`, or `docs/ai-daridev/log.md`
   when that is the memory) with a `# Log` header when missing, then append 4 lines max:

   ```markdown
   ## <slug> — <date>
   Shipped: <one line, plus the proof when review was skipped, and the evidence state when waived
   or archived anyway — `evidence: waived pN` / `archive anyway: no evidence on pN`>.
   Decided: <docs/decisions/NNNN-<slug>.md — only when written this run or already covering the card>.
   Follow-up: <only when a card exists — #id>.
   ```

   A slug already in the log was reopened: append `— re-shipped <date>`, never a duplicate and
   never a silent skip. A block that moved with a repo migration moves with it.
7. **Commit offer.** When this run wrote files (the log, an ADR, the spec sentence), ask once with
   the question tool (the Ask section of `../daridev-odoo/SKILL.md`): the branch, the explicit paths, then
   `Commit these N files on <branch>?` with `Commit and push` (recommended), `Commit, no push`,
   `Leave it`. Yes → stage only those paths, commit and push. Leave it or a dismissal → print the
   message and stop. Paths already dirty before this run are named, never staged. A subagent, or a
   session with no question tool, takes `Leave it`. Never offer that push on `<default>`: canonical
   on `<default>` prints the message only — the offer runs from the card worktree or canonical on
   `<user>`.
8. **Follow-up Ask.** When a follow-up matters, Ask once with the question tool (the Ask section):
   on — `Create follow-up card now?` with **Create follow-up card now (Recommended) / Drop it**
   (dismissed = Drop it; Create makes one backlog card exactly like a split card — resolved tags,
   assignee, brief from the log's Follow-up line, no subtasks); off — **Print brief in chat
   (Recommended) / Drop it** (never a card in an off session). Campaign → never ask: drop it (a
   lasting decision parks instead). No prose backlog. Close prints
   (the Report section): the gate result in one plain line, the ADR line when one was written, the log entry
   as appended, and the commit message when the offer was declined — never a writes/fields list.
   Then end the turn with the 'From a phase block' section of `../daridev-status/SKILL.md`, as the last output.

Off: no card, no stage; the step-2 temp check still applies — the log, the spec sentence and
steps 4, 5 and 7 only.

## Never

Set the green dot, set `1_canceled`, create a card silently, write above the root, append to a
legacy `decisions.md`, archive a card with an open step or a bare visual step (without
"archive anyway") or on one confirmation, invent a retro.
