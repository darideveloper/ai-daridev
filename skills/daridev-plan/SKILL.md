---
name: daridev-plan
description: Plans work at two granularities — split an idea into one-line briefs, or refine one card into Done-when and steps with checks — and audits any plan read-only, with or without Odoo. Writes no code.
disable-model-invocation: true
---

# Plan

You propose, I decide. No code.

**Mode first.** Report it as the literal first line — nothing before it. The line is
`Odoo: on · <project>` or `Odoo: off · chat-only`, printed verbatim (never a `Mode:` label). A card
or `--odoo` means on; a pasted one-liner means off; nothing and no prior answer → ask once with the
question tool (the Ask section of `../daridev-odoo/SKILL.md`), `Odoo this session? [y/N]`, default no.

**Render contract.** The chat render and the card's `Steps` are two shapes of one plan: the card
keeps `- [ ]` and `check:`/`files:` and never a glyph, the chat shows `- ☐` and `- ☑` and never
writes one back. A bare `- pN`, a plain `- ` under a step, or a command at column 0 is a render bug.
`## Render` owns the shape; this paragraph only names the two shapes.

Before the first write, read `../daridev-odoo/SKILL.md`: it owns the root memory and, on Odoo,
mode, stages, moves, assignees, the subtasks and the description zones. Never restate it.

## Modes

1. `split` → split mode.
2. `check` → check mode (a card inside makes it the workflow check).
3. A card (`#id`, URL, a card name, `--card`, `card/<slug>`, `story/<slug>`) → card mode. A single
   line is tried as a card name before rule 5; unmatched, it falls through and is never an error.
4. A pasted block with a step list, headings or more than one line → check, standalone.
5. A one-liner → card mode, Odoo off.
6. Nothing → ask once with the question tool (the Ask section of `../daridev-odoo/SKILL.md`):
   "An idea to split, a card to plan, or a plan to check?" — options **Split / Plan a card / Check a
   plan (Recommended)**, dismissed = stop.

`check --no-tests` → code-only: read the code, skip the `check:` commands (campaign mode).

Ambiguous 4/5 → ask once with the question tool (the Ask section of `../daridev-odoo/SKILL.md`).
A bare number is not a card: `14842` → say so and continue standalone.

## Split

One question at a time, recommended answer first (the Ask section of `../daridev-odoo/SKILL.md`).
New project → stack only, not architecture. Ask about the expensive decisions (tenancy, roles,
offline/sync, i18n/currency) without designing them.
Output: `Context` + ≤10 one-line briefs as plain bullets (they are scope, not steps), first one a
walking skeleton; `Requires: #N` only when a story cannot stand alone. Gate: Ask once with the
question tool (the Ask section) — on: `Create N cards in Odoo backlog?` with **Create cards
(Recommended) / Briefs only / Cancel** (dismissed = Briefs only, print the Odoo-not-updated line);
off: `Approve these briefs in chat?` with **Approve (Recommended) / Cancel**. Approved and on:
create the cards: backlog stage, `sequence` max+10, the resolved `card_tag`,
`card_tag_extra` and `agent` tags as `tag_ids: [[6, 0, [<ids>]]]` (the Tags section of `../daridev-odoo/SKILL.md`), assignee `[[6, 0, [<uid>]]]`, `Requires` as `depend_on_ids`, description
`<h1>{title}</h1><p>{problem}</p><p><em>daridev: card/{slug}</em></p>`, no subtasks.
After the batch, re-read each card's `tag_ids` and fix a mismatch before the report. Off → print
the block. Guards: no self-link, no duplicate, same project, no cycle, never remove a link.

## Card

1. Load the card or pasted text. Read `docs/records/spec.md` (or the old path), the code the work
   touches, `rg docs/decisions/ 2>/dev/null` (or `docs/ai-daridev/decisions.md`, read-only — the
   legacy file is never written), and `depend_on_ids`.
2. A blocker that is not `1_done` outside Cancelled is a hard stop with one line on what unblocks it.
3. Brief:

   ```markdown
   Problem: <observed, with the path or surface>
   Done when:
   - <outcome, one per surface>
   Out of scope: <one line>
   Touched: <files / systems>
   Steps: <write shape in ../daridev-odoo/SKILL.md · chat shape in `## Render`>
   ```

   No persona, no "so that", no separate criteria. `Done when` names every surface for a gate,
   permission, limit or export (list, detail, each export, bulk action, autocomplete, API) and stays
   plain bullets — it is outcomes, not a checklist. 3–7 steps, one action each, ≤80 chars in the
   action, verb first, each with a `check` and an owner. The `Steps:` list is what the card carries
   inside one `<pre>`, so keep the two-space `check:`/`files:` fields and never fence a command
   here; the chat render (`## Render`) shows each check as `  - ☐`. A visual step
(the Evidence section of `../daridev-odoo/SKILL.md`) carries a two-space `visual: yes` field in the card `Steps`;
absent means non-visual. Never invent; ask once with the question tool (the Ask section of
`../daridev-odoo/SKILL.md`), options **visual: yes / not visual** plus the free-text escape.
4. Audit before the gate: coverage, scope creep, order, risk, visual marking, a simpler alternative.
   Work its gaps in the Check loop: auto-fix the unambiguous; ask one question at a time (question
   tool, the Ask section) for each gap that changes an action or needs missing data; fold each answer
   in before the gate.
5. **Gate.** Show the brief and the steps, rendered as `## Render`, then one line naming what apply
   touches — the description top, N subtasks (M visual), the stage. The mechanics (the `<pre>`,
   `sequence`, the assignee list) print only on `show writes`. Then Ask once with the question tool
   (the Ask section): on — `Apply this plan to #<id> "<name>" in Odoo?` with **Update Odoo card
   (Recommended) / Chat only — don't write / Show writes first** (dismissed = Chat only + the
   Odoo-not-updated line; Show writes prints the mechanics and re-asks the gate); off — `Approve
   this plan in chat?` with **Approve (Recommended) / Edit / Cancel** (dismissed = Cancel). Invoked
   by a campaign → never ask (the Ask section: the campaign gate already answered). Only an approval
   applies; a chat-only answer prints the brief and steps and writes nothing.
6. Apply (approval only; a chat-only gate answer already printed the brief and stops here). On: one
   description write carrying the whole brief and `Steps` (preserving the review
   block, the evidence gallery, the slug line and any legacy tail) and `next:you` — set when p1 is
   `[you]`, cleared otherwise — + the subtasks in the
   shape given in the Subtasks section of `../daridev-odoo/SKILL.md`, each with an empty description, + the move to the
   sprint column (or in progress when there is no sprint stage) — only from the backlog or sprint
   column; a card already in progress, validated or complete keeps its stage and the gate says so —
   re-reading `write_date`, `stage_id`, `state`, `user_ids` and `tag_ids` first. After the subtask batch,
   re-read the children once — count, `parent_id`, `sequence`, `display_in_project` false, an empty
   `user_ids` and the `— [owner]` name — and fix a mismatch before the report. A card that already has
   a `Steps` block gets no second subtask set unless I say **refine**: then `Steps` is rewritten, the
   subtasks are reconciled by `sequence`, never appended, and a child that still carries an assignee
   is cleared in that batch. Off: print the brief and steps. Then end the turn
   with the 'From a phase block' section of `../daridev-status/SKILL.md`. Never green, never
   done, never cancel, never remove a blocker.

## Check

- **Workflow** (a card is named): read it, `docs/records/spec.md` (or `docs/ai-daridev/`), the
  related ADRs under `docs/decisions/` (or `docs/ai-daridev/decisions.md`, read-only), and the
  files the steps name. Read the steps from `Steps`; no block → legacy, read the subtasks. **Backfill:** give a legacy card a `Steps`
  block built from its subtask names and descriptions, classifying each step by
  the Evidence section of `../daridev-odoo/SKILL.md` and adding `visual: yes` where it applies, shown in the plan gate, then the one
  description write; leave the legacy subtask text as history. A step a subtask has and `Steps`
  lacks is a finding, and the backfill appends it. Audit, then two gates — the plan, then the
  writes (each Ask once with the question tool, the Ask section; the writes gate is the Changes
  gate below). Update only the description top, the subtasks and `next:you`. Never move or create
  a card.
  When it writes updates it binds the session to that card (the one-card rule in
  `../daridev-odoo/SKILL.md`); a standalone check never binds.
- **Standalone** (no card): no Odoo, no MCP, no writes to the board or docs. It reads the files the
  plan names and runs the `check:` commands; outside a repo it audits the text only. Never asks
  about Odoo. The two-gate rule does not apply; ask one question at a time (question tool, the Ask
  section) while auditing.
- A card named but MCP off or unavailable → ask once with the question tool (the Ask section)
  "treat it as standalone?" and continue.
- **Read the code.** `Touched:` and every path in the steps. None named → ask once with the question
  tool (the Ask section; free text) which files.
  Report `Read: file1, file2 — no write.` A missing file, a step the code already does, or a plan
  that contradicts the code is a finding.
- **Run the checks.** Unless `--no-tests`, the `check:` commands named in the steps, in order. Only
  test commands; never servers, migrations, deploys or destructive commands. A test to be written is
  `not yet written — expected`; an existing failure the plan does not address is a finding (a red
  baseline the plan is meant to fix is expected); a manual check is `manual — not run`. A Django
  test DB is throwaway; the product DB, Odoo and `docs/records/` are untouched. No `check:`
  commands → ask once with the question tool (the Ask section): run the suite or read-only
  (dismissed = read-only). Timeout per command. Report
  `step · command · result · implication`.
- **Report the state, not the plan.** In a standalone check, a step whose outcome already holds is
  `already satisfied` — `- ☑` with its checks `  - ☑`, a finding, never a to-do; a partial
  outcome is `- ☐` with `partial: <what holds> · <what does not>`, its passing checks `  - ☑`
  and its failing ones `  - ☐`. For an imperative step (`mv`, `daemon-reload`,
  `git push`) run only a read-only probe derived from the step's outcome, never the action; a
  `check:` that is the action, or that only proves the action ran, is a finding. An executed row
  carries what you observed (command output or code read); never present the plan's `expected:`
  clause as the result. Filter a probe's own process before declaring it silent
  (`pgrep -af '[d]aily-master'`).
- Select the plan: pasted → last ~20 messages → ask once with the question tool (the Ask section;
  free text names the source). Extract the intent verbatim. Audit coverage,
  accuracy, scope creep, clarity, consistency, feasibility/order, risk, simpler alternative —
  including Done-when↔step↔check mapping (each check proves its outcome on its surface, never a
  pre-existing lookalike state), step order and preconditions, `Touched`/`files:`/check targets
  against the paths that exist or will exist, and Problem/Done-when/Out-of-scope against code,
  spec and ADR facts. Work the gaps as a loop: auto-fix the unambiguous silently; for each gap
  that changes an action, or needs data no source settles, ask one question at a time (question
  tool, section Ask in `../daridev-odoo/SKILL.md`), fold the answer in, and continue — a datum the card,
  spec, ADRs or your words settle is not re-asked, while one asserted only by the plan itself is a
  question candidate. No user to answer → section Ask defaults, and unanswered items print as findings,
  never invented answers. Campaign's `--no-tests` check never asks: an action-changing gap parks
  the card naming the change (campaign section 4.1). Never invent; >10 gaps → stop.
- Map every requirement to a step; the count belongs in `show audit`, never in the render. Render it
  as `## Render` says — never the write shape. A finding that changes no action still prints, one
  sentence under the steps; `show audit` / `full report` expands the detail.
- **Changes.** When the check updates an existing plan (workflow, or standalone against its
  selected source), its plan gate lists the changes above the render: one plain line per applied
  change with its reason (a finding or your answer), `no changes` when none; a legacy backfill
  counts as a change. A finding that changes no action stays a one-sentence finding, never a
  change line. Then the writes gate (workflow only): Ask once with the question tool (the Ask
  section) — `Update #<id> "<name>" in Odoo with the changes above?` with **Update Odoo card
  (Recommended) / Chat only — no write / Show writes first** (dismissed = Chat only + the
  Odoo-not-updated line; Show writes prints the payloads and re-asks). Campaign's `--no-tests`
  check never asks (above); standalone has no writes gate.

## Render

Return the full plan every time, even when nothing is asked. The render is the decision, not the
payload: why, what will be true, what is out, what changes, then the steps. The card's `Steps` block
is the write format; the mechanics stay behind `show writes`.

- `Problem`, `Out of scope` and `Touched` print as the plan carries them; a plan without one says
  nothing there rather than inventing it. `Done when` is one bullet per surface, never one
  `;`-joined sentence.
- A card render carries no `Read:` line and no card/stage line — the mode line names the card and
  the gate line names the stage. A standalone check still reports what it read (the Check section).
- A step names what it touches in plain words and keeps the id only where it is shorter:
  `p3 Write the US-hosting decision record (0039)`. Never open a step with a bare number. The
  80-char action cap wins; when the name does not fit, the id moves to the `check` line.
- A check states what will be observed in the words the reader cares about — `0039 exists and quotes
  her sentence` — never a negation of the artifact (`no Status field`, `byte-identical to today`).
- Visuality is card-only (`visual: yes` in `Steps`, step 3 of the Card section); the chat render and subtask names
  never carry it — the gate line counts visual steps.
- Every step is `- [ ]` in the card, always; the chat render shows `- ☐` for open, `- ☑` for a step
  already `1_done` or — in a standalone check — already satisfied, and for a check that passed. It
  never writes the glyph back: in a card the subtask is the status, so a step the code already
  satisfies with an open subtask stays `- [ ]` there and reads `already satisfied in code` in chat.
  In a workflow check the step glyph is the subtask's state — an open subtask keeps `☐` even when
  its check row reads `already satisfied in code`; the `☑` step glyph for a code-satisfied step is
  standalone-only.
- One check per line as `  - ☐`, one fence per check indented to that row's content column (4 spaces
  under `  - `), never at column 0 — a column-0 fence closes the list and flattens every step after
  it — and never inline after the step as well. ≤6 change rows. Never fence the whole plan. A check
  identical to the step above's prints `  - ☐ same check` with no fence and no repeated command.

Before sending, assert: every step line starts `- [☐☑] pN ` and ends `— [agent|you]`; every line
that starts `  - ` carries a box; no fence starts at column 0; and a card plan carries `Problem`,
`Out of scope` and `Done when` as a list. On failure, re-render instead of printing. A check row
never presents the plan's `expected:` clause as the result — `## Check` owns that rule and
`--no-tests` states the code read.

````markdown
## Plan: <title>
_standalone · no card_        <!-- standalone only; a card render carries no such line -->

**Problem:** <one sentence, observed, with the path or surface>
**Done when:**
- <outcome, one per surface>
**Out of scope:** <one line>
**Touched:** <files / systems>

- ☐ p1 <verb> the <object in plain words> (<id>) — [agent]
  - ☐ `<path>` — what the check proves · <result>
    ```
    <the check command>
    ```
- ☐ p2 <verb> the <object> — [you]

_<N> steps · <N> yours_
````

Check render, same shape (standalone; a workflow check's step glyphs follow the subtasks):

````markdown
- ☑ p1 <done action> — [agent]
  - ☑ `<path>` — what the check proves · already satisfied: <observed>
- ☐ p2 <partial action> — [agent]
  - ☑ `<path>` — what the check proves · partial: <holds>
  - ☐ `<path>` — what the check proves · partial: <missing>
- ☐ p3 <open action> — [agent]
  - ☐ `<path>` — what the check proves · <observed>
- ☑ p4 <manual action> — [you]
  - ☑ `<path>` — what the check proves · manual — confirmed by you
````

A dropped step stays `- ☐` and carries `(dropped)`; its checks stay `  - ☐`. A manual check not
run is `- ☐` with `  - ☐`; confirmed by me flips both to `- ☑`. Under `--no-tests`, a check the
code already satisfies is `  - ☑` reading `code read`, otherwise `  - ☐`.

## Never

Write code. Create a card in check mode. Move a card. Delete a subtask. Touch the review block, the
evidence gallery, the slug line or a legacy tail. Invent a requirement. Fence the whole plan. Print
a bare id.
