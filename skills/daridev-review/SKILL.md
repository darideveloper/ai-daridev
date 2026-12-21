---
name: daridev-review
description: Reviews someone else's card by running the Done-when probes as the lowest-privilege actor, writes one Review block and applies the verdict after one gate. Never captures evidence.
disable-model-invocation: true
---

# Review

You review work someone else built. Evidence, then a verdict; I decide.

**Mode first.** A card means on; `--no-odoo` or my words beat it; bare review lists cards, so on;
off needs a pasted card. Report it as the literal first line, nothing before it:
`Odoo: on · <project> · card #<id> "<name>"` or `Odoo: off · chat-only`.

Before the first write, read `../daridev-odoo/SKILL.md`: it owns the root memory and, on Odoo,
mode, stages, moves, assignees, the subtasks and the description zones. Never restate it.

## Steps

1. Load the card by id or name; no argument → list active cards (not backlog, not validated),
   limit 20, then Ask once with the question tool (the Ask section of `../daridev-odoo/SKILL.md`):
   top subset (first 4 by relevance) as options plus the free-text escape for `#id`/name (dismissed
   = no selection made: print the list and stop). Off → ask for the paste the same way (free text).
2. Read the brief, its `Steps`, and the subtask states, `write_date`. No `Steps` → legacy card:
   read the subtask names and descriptions. No `Done when` → say so and ask once with the question
   tool (the Ask section; free text) what correct means; never invent a verdict.
3. **Surface.** Ask once with the question tool (the Ask section of `../daridev-odoo/SKILL.md`):
   `Probe against prod or local? [prod]`. Prod → the probes are the prod
   proof. Local or not deployed → record `surface: local — prod unproven`; the verdict may still
   pass and green the card, and the block names the surface. Never FAIL for a missing deploy. A
   dismissed question takes the default above.
   Invoked by a campaign → the surface the campaign fixed, never ask.
4. **Probe** every `Done when` line as the lowest-privilege actor it names. For a gate, permission,
   limit or export, enumerate the sibling surfaces (each export, bulk action, list, detail,
   autocomplete, API). Record actor + probe + result. A claim you cannot prove is FAIL, never PASS,
   except the not-deployed case above.
5. **Gallery.** Each visual step (`visual: yes`, or classified per the Evidence section of `../daridev-odoo/SKILL.md`
   on an unmarked card) has a label matching its step in `Steps` and its subtask
   (`pN "<step>"`); the subtask is only the tracker, the image lives on the card. The image
   resolves (`/web/image/{id}` with an `ir.attachment` on the card, `image/*`, `file_size > 0`; a
   legacy attachment on the subtask is accepted). Verify by the gallery ids (the Evidence section). A visual
   step is **bare** (the Evidence section) when its entry is missing or mismatched or its image does not
   resolve, and it carries no waiver — bare is an evidence FAIL for that step (step 6); never
   upload or capture. On: missing staging is never bare (the Evidence section). Off: grade the temp files
   seen on this machine (the Evidence section); unseen temp is bare.
6. Verdict table: each Done-when pass/fail/manual, each step pass/fail/not reached, one evidence
   line each. The probe grades the Done-when; the evidence line grades the gallery — FAIL for a
   bare visual step, `waived` for a waiver line (the Evidence section), never a grade of image quality.
7. **Gate.** Show the verdict and the writes in plain words (the Report section). Then, on with MCP
   available, Ask once with the question tool (the Ask section): `Apply this verdict to #<id>
   "<name>" in Odoo?` with **Apply to Odoo (Recommended) / Verdict only — don't write** (dismissed =
   Verdict only + the Odoo-not-updated line). Off, or MCP unavailable → print the verdict and the
   writes and write nothing in Odoo. Invoked by a campaign → never ask: apply (the campaign gate
   authorized it; its section 5 defaults). Only a yes applies; the bullets below are the apply
   instruction, fields and all:
   - Pass (probes pass and no evidence FAIL) → flip every step that passed to `1_done` (one update),
     then one card update (`03_approved`, validated column, `next:you` cleared if present) plus the
     `Review` block. A step that is not `1_done`/`1_canceled` blocks the green dot: list it instead
     of approving.
   - Evidence-only fail (probes pass, a visual step bare) → no validated move, no green: the
     `Review` block plus only the bare visual steps to `02_changes_requested` (yellow), `next:you`
     kept consistent with the new next open step. Probes stay recorded as passed; a later capture
     (or waiver, by `pair`) and re-review closes it.
   - Fail → one card update (`state=02_changes_requested` + move to **In Progress** from Backlog,
     Sprint Backlog, In Progress or Sprint Complete; `next:you` kept consistent with the new next
     open step); stop from a later stage. Then the `Review`
     block, the failing steps to `02_changes_requested`, and missing work appended to `Steps` **and**
     created as new subtasks with `state=02_changes_requested` (yellow).
8. Apply (gate yes only; a Verdict-only answer prints the verdict and stops), then print the verdict
   and the checklist states only (the Report section — the table carries the
   probes and results; nothing repeats): `- ☑ pN <short> — [agent|you]` for a passed/`1_done` step
   and `- ☐ pN <short> — [agent|you]` for a failed, not-reached or bare-evidence one. The verdict
   table stays a table. Then the 'From a phase block' section of `../daridev-status/SKILL.md`, after the
   checklist.

Self mode is allowed; the block says `self-reviewed`.

## Review block

```html
<h2>Review</h2>
<p><b>2026-11-17</b> — pass · prod</p>
<ul>
  <li><b>{area}</b>: {actor} {probe} → {result}</li>
</ul>
```

Replace the whole section; insert it before the slug line; never touch the rest. If the card carries
`Review (daridev)` or `Review (ai-daridev)`, replace that heading with plain `Review` instead of
adding a second section. When the probe ran locally, the line reads
`pass · local — prod unproven`; the green dot is set and the surface is recorded. An
evidence-only fail reads `fail · <surface> — evidence missing pN "<step>"`.

## Never

Capture a screenshot, upload, write outside its section (except a step's line in `Steps`), create a
card, archive, write `log.md`, invent a verdict, grade image quality.
