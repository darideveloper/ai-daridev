---
name: daridev-odoo
description: The Odoo rules every daridev phase shares — per-session mode, project and stage lookup, one write per move, assignees, the description zones, subtasks and the evidence upload. A contract, not a phase.
disable-model-invocation: true
---

# Odoo

Read **Root memory** and **Mode** first, even when the session may end up off. When it is on, read
the rest before the first write. This file is the only copy of these rules; the phases never
restate them.

## Root memory

The root is the nearest `AGENTS.md` holding `<!-- daridev:start -->` (or the legacy
`<!-- ai-daridev:start -->`). Its memory is `docs/records/`; if only `docs/ai-daridev/` exists, it
is the memory: read **and write** it in place (`spec.md`, `log.md`) and print the
`git mv docs/ai-daridev docs/records` hint. Never create `docs/records/` beside it. If both exist,
use `docs/records/` and report the stale one. Nothing is written above the root.

`decisions.md` is retired: read it, never append. Lasting decisions are ADRs under
`docs/decisions/`, one per file, named `NNNN-<slug>.md` — zero-padded from `0001`, next = highest
existing + 1, slug kebab-case, numbered per repo, never reused. A `decisions.md` still in the
memory root is frozen by the first ADR: `mkdir -p docs/decisions` and `git mv` it to
`docs/decisions/legacy-decisions.md` unless that file is already there.

Memory is created by the write that needs it, never as empty stubs: in the memory root
(`docs/records/`, or the legacy `docs/ai-daridev/` in place) `pair` creates the folder and
`spec.md`; `archive` creates `log.md` with a `# Log` header;
`docs/decisions/` exists once an ADR is written.

## Mode (per session)

| Signal | Mode | Ask |
|---|---|---|
| `--odoo` / `--no-odoo`, or I say it | that | never |
| A card: `#14842`, a task URL, a card name, `card/<slug>` or `story/<slug>` | on | never |
| `plan` with pasted text or a one-liner | off | never |
| `plan` with nothing, no prior answer | — | once, default no |
| `pair` with nothing | off | never |
| `review` / `archive` bare | on, they list cards | off needs a pasted card/brief |
| `campaign` | on | never; no `odoo_project` → stop |

- `--no-odoo` beats a card: off, and the card is ignored in one line.
- First line of every phase: `Odoo: on · <project> · card #<id> "<name>"` or `Odoo: off · chat-only`.
- Second line of every on session, before any other output:
  `Identity: <username> (uid <n>)` — both from `odoo_connection_info`. No such tool → ask once (the
  Ask section below; free text), never guess; with MCP unavailable the line is omitted. Both lines print once per session, in its
  first message — never per step or turn; a campaign scheduler prints them once and relays child
  results without them (the Report section).
- On with no `odoo_project` → ask for the exact project (the Ask section; free text) and offer the
  block line.
- MCP unavailable → print what it would write, continue in chat, never guess an id. (Visual
  steps: the Evidence section — no temp fallback while on.)

## Ask

An ask is a tool call, not a paragraph. When the harness has a structured user-input tool (whatever
it is called there — OpenCode's is `question`), use it: one question per call — or one call with the
batch only when the phase defines the batch (campaign pre-flight; pair close's green+spec) — the
phase's literal prompt string as the question, the recommended option first and labelled
`(Recommended)`, and the harness's free-text escape as the way out. Long lists (cards, stages, tags)
offer only a short recommended subset as options plus the free-text escape for the rest. The
backticked prompt in a phase is that question, never text to print and then wait behind: a session
that prints `Pace: …` as prose and stops has asked nothing. Showing the thing a gate offers to show
(`show writes`) and re-asking the same gate is that gate continuing, not a second ask.

Without such a tool, print the question with NUMBERED options and its default, then stop. Every gate
names its own dismissed outcome: an information ask takes its documented default; a write gate takes
NO write (the `archive` double verification is the model — a dismissal is a no there and at every
write gate); a selection ask makes no selection (print the list and stop, never default-pick);
pair's per-step yes dismissed stops the run and stages nothing. A declined or dismissed write gate
prints one plain line: `Odoo not updated — <what> stays in chat only` (the Report section).

Write-gate options name the Odoo consequence in plain words and adapt to the mode line: off shows
chat-only choices and no Odoo button; on with MCP unavailable there is no gate question at all —
print what it would write and continue in chat (the Mode section). Invoked by a campaign, a gate is
already answered by the campaign gate: never ask — the campaign defaults table (its Deviations
section) says what each ask becomes. A subagent has nobody to answer: take the phase's or campaign's
default, never a question it cannot get.
## Report

Chat is for decisions; the card is the record. Every phase's chat output follows this section; a
phase adds only its own template lines (plan's render, pair's step and close shapes, review's
table, archive's close, campaign's report, status rows) and never restates these rules.

- **Outcomes, not artifacts.** Chat carries what changed and what I must do or decide. Card shapes
  stay on the card: no `<code>` evidence lines, no HTML, no state or field names (`1_done`,
  `03_approved`, `date_end`), no check/flip/re-read diary — the whole verification claim is
  `check green`. Writes at a gate are named in plain words (move to Validated, add the Review
  block), never as field=value lists; the exact fields are the apply instruction, not the report.
  A declined or dismissed write gate prints `Odoo not updated — <what> stays in chat only`.
- **Once, at the end.** A step or phase reports once when it finishes; nothing is narrated between
  tool calls inside a step. Evidence or a probe already shown in a table or check line is not
  repeated in a list beneath it.
- **Headers once.** Mode and identity print in the session's first message only (the Mode section). A campaign
  scheduler prints both once; child results are relayed without them.
- **Short names.** Inline, a step is `pN <short>` — a ≤6-word paraphrase naming its object
  ("tasks persist locally", "filter buttons"); `pN` is the identifier and the short name a gloss,
  so wording may vary by session. Full step titles print only in a `[you]` handoff, the close
  checklist, and the plan render. A deferred, dropped or parked reason is stated once where it
  happens; a progress line after that carries only its count (`· 1 deferred`).
- **Progress.** `Plan <done>/<total> · next pN <short> ([agent|you])`. A finished plan has no next
  line — close prints the checklist and the evidence line instead; `next close` never prints.

## Reads

Every read is shaped: `fields`, `order`, `limit`. Without `fields` a read returns every field of
`project.task` — descriptions included — 67k characters that every later turn pays again.

- `limit` 20 by default, 50 only with three fields or fewer (`id`, `name`, `stage_id`). Never widen
  a page to see more of a column — page with `offset`, after `odoo_search_count`.
- `order` always, so a bounded window is deterministic; newest rows read `id desc`.
- `description` never in a listing: one card, by `id`, when its plan or steps are needed. Only a
  campaign selection and `status`'s single-card read carry it, to spot a parked card and read steps.
- `odoo_export`, `odoo_model_info`, `odoo_get_view`, `odoo_modify_action` and `odoo_get_fields` are
  not reads: none of them runs on a normal read, and `odoo_export` only when I ask for it. A write
  that fails on an unknown field may take one `odoo_get_fields` call to find the real name.
- `odoo_connection_info` once per session — the identity line.

| Read | `fields` | `limit` |
|---|---|---|
| a card by name or slug | `id, name, project_id, stage_id` | 20 |
| one card before a write | `stage_id, state, date_end, write_date, user_ids, tag_ids` | 1, filtered by `id` |
| one card's description | `description` | 1, filtered by `id` |
| its subtasks | `id, name, state, parent_id, sequence, display_in_project, user_ids` | its children |
| the board or a column | `id, name, stage_id, user_ids, tag_ids, priority, date_deadline` | 20, or 50 with `id, name, stage_id` |
| the evidence attachment | `id, name, mimetype, file_size, res_id` | 20, `order: id desc` |
| who am I | — `odoo_connection_info` | once a session |

## Config

Read `odoo_project`, `odoo_stage_done`, `card_tag`, `card_tag_extra`, `deploy_url`, `deploy_expect`,
`dev_cmd`, `dev_url` from the root block. `dev_cmd`/`dev_url` name how the campaign `--human`
loop raises the worktree dev server and detects readiness; absent, `--human` stops in pre-flight
(§Campaign). The block keeps its tolerance: dashed or bare keys, an optional
`## Workflow config` heading, keys alone with no prose. Identity is never read from it — it is the
MCP uid (the Mode section).

Resolve the project by exact name, and each tag by exact name inside it — a tag matches when its
`project_ids` is empty or contains the project; 0 or 2+ → stop and list as Ask options (top subset +
custom escape). No `card_tag` on an on session → ask once with the question tool (the Ask section),
never guess. Resolve stages inside that project (`project.task.type` whose
`project_ids` contains it). Backlog = lowest `sequence`; sprint = name matches `sprint backlog`;
in progress = `in progress` (case-insensitive); validated = `odoo_stage_done`. Cards are found by
`<p><em>daridev: card/<slug></em></p>`; legacy `story/`, `ai-daridev: story/` and `engram: story/`
are accepted on read. No `#id`, no slug, no match inside `odoo_project`, and the reference is still
unclear → `odoo_search_read project.task` with `name ilike` on its longest word, `limit 20`; report
the project the card came from; 2+ → list `#<id> "<name>" · <project>`, never guess.

## Tags

A card carries exactly the resolved `card_tag` plus `card_tag_extra` when the block declares it,
plus at most two system tags:

- `agent` — added at creation by plan, never removed.
- `next:you` — present exactly while the next open step is `[you]`; the only tag a later write may
  change, and only in the same call as the write that changes the next open step.

Creation writes `tag_ids: [[6, 0, [<ids>]]]` with `card_tag`, `card_tag_extra` and `agent`, then
re-reads `tag_ids` and fixes a mismatch before reporting. The write that establishes the next open
step adds `next:you` when that step is `[you]` and clears it otherwise; no other tag, and no other
tag write on an update. A card found with extra tags is reported in one line, never silently
rewritten; normalising one takes my explicit request.

## Moves

A move is one write: `stage_id` + `state` (+ `date_end` only when the state is `1_done`) together.
The one state-only write is
`pair`'s close: `state=03_approved`, `stage_id` and `date_end` untouched, when no step is open and I
said yes (in a campaign, the gate in section 2 of daridev-campaign is that yes). It is the green dot in the column the card
already sits in, never the validated move.
→ validated = `03_approved` (review) or `1_done` (archive skip-review); `date_end` is stamped when
the card reaches `1_done`, because Odoo clears it on any other state;
→ an active stage = `01_in_progress`; → backlog = explicit reopen only; → Cancelled = `1_canceled`
with my approval. Never move a subtask or an archived card. Never enter validated without review
unless it is archive's skip-review close.

One card, one session: the in-progress column is the claim, and a session that finds the card
changed under it stops and reloads instead of continuing. Two sessions never work the same card; the
second one says so in one line.

One session, one card: the first card a writing phase (`plan` card mode, `split`, `pair`, `review`,
`archive`, workflow `check`) names binds the session — by `#id`, or by slug/brief off-mode —
archived or not. A later writing phase naming another card stops before any write for it, in one
line and without asking: `This chat already worked #14842 "retry upload" — one card per chat. Open
a new chat for #14850 "billing export".` Exceptions: `campaign` (its own gate and batch), read-only
`status`, and standalone plan `check` with no card writes (they neither bind nor break the rule);
workflow `check` binds like the other writing phases, so `plan` → `check` → `pair` on one card in
one chat is the normal flow. `split` unbound binds the session to its batch and ends there — a
`pair` in the same chat stops as above; already bound, `split` stops too.

## Branches

- `<default>` — the remote's default branch: `origin/HEAD` without the `origin/` prefix; else
  `main`, else `master`; else unresolved — never guess another name. Unresolved, `pair` still
  refuses the literal names `main`/`master` as `<user>`. Unresolved, `status` prints
  `merged`/`deployed` as `—` and campaign parks its promotion check; every phase reads
  `origin/<name>` refs for `<default>`, never a bare local name.
- `<user>` — the dedicated branch of whoever is working: a single-token name (no `/`), never
  `<default>`, never a `feat/...` or `story/...` card branch. Read at creation from
  `git branch --show-current` in the canonical checkout; on resume inside `feat/<user>/<slug>`, the
  segment between the two slashes. No Odoo note, no config key, no identity lookup.
- Card branch `feat/<user>/<slug>`, worktree `<repo>-<user>-<slug>`, merge target `<user>` — the middle
  segment is the target, re-derivable from the name on any machine, in any later chat. Creation branches
  from canonical's committed HEAD; uncommitted changes stay in canonical, never carried into the
  worktree. Integrate and promote with fast-forward or merge commit, never a multi-commit squash —
  `git cherry` cannot see a combined patch as merged. `<default>` receives a promotion only from
  you, outside the skills; `campaign` parks
  for it (§Campaign owns that flow).

## Assignees

One identity. The card's assignee is the MCP uid, written at creation and when the card has none; a
card owned by any other uid keeps that owner and reports it as `owned by uid <n>`. A named person
resolves exactly. Derived, reported, not asked.

The card is the only assignment surface: a subtask never carries an assignee. Its step name says who
acts and `next:you` says when that is me.

`next:you` mirrors the next open step: lowest `sequence` child not `1_done`/`1_canceled`;
`02_changes_requested` is open, for its own owner. Set it in the same write that makes a `[you]`
step next; clear it in the write that flips, cancels or closes it. Re-read `stage_id`, `state`,
`user_ids` and `tag_ids` immediately before a write that touches any of them; a change since the
load → stop in one line and reload the card.

## Description — four zones

```
[plan]      <h1>, Problem, Done when, Out of scope, Touched, Steps
[review]    <h2>Review</h2> ...                  (above the slug line)
[evidence]  <h2>Evidence</h2> ...                (append-only; see Who writes what)
[frozen]    <p><em>daridev: card/<slug></em></p>
[legacy]    <h2>Evidence (ai-daridev)</h2> ...   (old cards; byte-for-byte)
```

The description is the whole plan: a teammate without Odoo MCP copies it and has every step, owner,
check and file. The subtasks are a checklist, never a document.

`Steps` is one `<pre>` block of markdown so a copy keeps its shape. Every step line stays `- [ ]`
— the subtask `state` is the status — the `check:`/`files:` lines are two-space fields, and `<`,
`>`, `&` are escaped. A visual step (the Evidence section) carries one more two-space field, `visual: yes`;
absent means non-visual on a marked card:

```html
<p><b>Steps</b></p>
<pre>- [ ] p1 Add a hidden status region — [agent]
  check: npx playwright test tests/e2e/scan-report.spec.ts
  files: src/layouts/Layout.astro, tests/e2e/scan-report.spec.ts
  visual: yes
- [ ] p2 Run the mobile suites — [agent]
  check: npx playwright test --project="local: mobile-chrome"
</pre>
```

The `<pre>` block is the write shape, not a render: renders use `- ☐` for a step and `  - ☐`
for each check. `☑` is chat-only and never written to the card.

**Step rendering, every phase.** A chat step list writes `- ☐ pN` / `- ☑ pN`, with each check
under it as `  - ☐` / `  - ☑`. The card `Steps` keeps `- [ ]` and the `check:`/`files:` fields;
`☑` is chat-only and never written to the card. A step named inline (a progress line, a table cell,
an evidence label) keeps its inline form; an evidence label is never a step; a handoff's
`what/files/check/then` are fields, not checks; a summary line may omit its checks and names its
step `pN <short>` (the Report section). A dropped step
stays `- ☐` and carries `(dropped)`.

Headings: new writes use plain `Review` and `Evidence`. On read, `Review (daridev)`,
`Review (ai-daridev)` and `Evidence (daridev)` are those same zones, told apart by position
(review above the slug line; the live evidence zone after it and before the slug; the legacy
`Evidence (ai-daridev)` tail after the slug). A phase that writes its own section normalises a
suffixed heading to plain in the same write, and never creates a second section because a suffixed
one is already there.

`plan` writes the first zone, rewrites the slug line to `card/<slug>`, and preserves everything
after it (or after an existing `Review` heading) byte-for-byte, including the evidence gallery. A
legacy tail may be collapsed to one attachment pointer only with approval. `review` replaces only
its section, inserting it before the slug, and mirrors a new or refused step into `Steps`.
`campaign`'s park line is the only other write inside `Steps`. `pair` appends the evidence gallery;
the campaign's re-capture and a teammate without MCP write it too. Nobody else writes the
description. Cap: the brief above `Steps` is 10 lines; `Steps` is 3–7.

## Subtasks = tracking

`name` = `pN <step> — [agent|you]`, `description` empty, `parent_id`,
`sequence = index × 10`, `state=01_in_progress`, `display_in_project=False` — Odoo defaults it
true, so a subtask created without it becomes its own card in the project — and `user_ids: []`,
because Odoo appends the creating user to a create without it (`default_get`) and the empty list is
what stops it. Never write the subtask's `project_id`, `stage_id` or description; the name mirrors
its line in `Steps` and the detail stays there. A refine clears a child that still carries an
assignee, in the same batch that reconciles the steps. A subtask never carries information the
description does not: every step, rename, drop and park is mirrored into `Steps` in the same write.
A card with no `Steps` block is legacy — read the steps from its subtasks. On a legacy card, new
steps start at `max+10`; open legacy steps superseded by a new plan become `1_canceled` +
` (superseded)` with approval; a `1_done` step is never renamed or dropped. Review-created
missing-work steps use `state=02_changes_requested` (yellow). States: `01_in_progress` · `1_done` ·
`02_changes_requested` · `1_canceled`. Never delete a subtask.

## Evidence

The card shows the screenshots in `Evidence`, one entry per step, labelled
`pN "<step>" — [owner] · <surface>` (`prod`, `staging`, `local`), with ` — not deployed` appended
while that surface is not deployed.

**Visual** ⇔ the step changes rendered output (template, CSS, component, admin UI, email, PDF)
or a `Done when` line names a surface a user sees. `plan` marks it with `visual: yes` in `Steps`;
on an unmarked (legacy) card the reader classifies by this definition and reports the
classification per step — never silently defaults to a `<code>` line.

- The image is attached to **the card** (`ir.attachment`, `res_model=project.task`,
  `res_id=<card>`, `image/*`, > 0 bytes), named `pN-<step>.png`; the card renders
  `<p><img src="/web/image/{id}" …/></p>` under the label. A legacy attachment on a subtask is
  accepted on read.
- A teammate without MCP pastes the image into `Evidence`; Odoo attaches it to the card
  the same way.
- One entry per step; a re-capture replaces it; old attachments stay as history.
- A non-visual step gets one `<code>` line under the label instead of an image; the text must be
  non-empty and the label must match a step in `Steps` and its subtask.
- A visual step may instead carry one waiver line under its label:
  `<code>waived: <reason> — <who> <date></code>`, written by `pair` or the card editor. It satisfies
  the gate, is reported as waived (never silently), and is never written by `campaign` — a campaign
  parks a bare visual step instead.
- `pair` creates `Evidence` only when no live evidence heading (plain or `Evidence (daridev)`) sits
  after the `Review` block and before the slug line; it appends one entry per step, replacing that
  step's entry on a re-capture, and normalises a suffixed live heading to plain in the same write.
  It never appends to the legacy tail after the slug line.
- MCP on — temp staging only: capture to `/tmp/opencode/daridev-evidence/<date>-<slug>/pN-<step>.png`,
  attach to the card, verify attachment + gallery. Staging is never evidence: keep it until
  `pair` Close (`campaign`: per-card cleanup), then discard — missing staging is never bare.
- MCP off — temp is the evidence: the same temp path outside the repo, captured and validated on
  the same machine (another machine: files sent first; unseen = unproven); discard after off
  `review`/`archive` completes.
- On + MCP unavailable is not off: no temp fallback. `pair` hands the visual step off as `[you]`
  with the temp retained — flip only after MCP returns and the attach verifies, or a manual
  `Evidence` upload verifies by gallery ids. `campaign` parks instead.
- Verify before flipping (`pair`): the image resolves and the attachment row is on the card, `image/*`,
  `file_size > 0`; for a code line, the text is non-empty. Verify by the `/web/image/{id}` ids in
  the gallery entries — read those attachment rows by id (paginate `res_id=<card>` only when a
  row is missing); the newest-20 window (the Reads section) alone can miss an older step on a card with
  re-capture history. Never a `.txt` link as the only proof; never delete an orphan. The probe
  block in `Review` is what proves the Done-when.
- **Bare.** On: gallery entry missing/mismatched or image unresolved, and no waiver. Off: temp
  file missing/unseen or label mismatched, and no waiver.
- **Completeness gates.** `pair` Close — on: gallery-resolved or waived; off: temp exists + label.
  `review` Pass — on: gallery only; off: temp seen. `archive` — on: gallery only, bare is drift;
  off: temp check, missing is drift. Missing staging is never bare in any on-mode gate. `archive`
  drift continues only on "archive anyway", recorded in the log (`daridev-archive`). Cleared
  (`1_canceled`) steps need no evidence. `campaign` parks a gallery-bare step instead of waiving it.

## Who writes what

| Write | Owner |
|---|---|
| description top: the brief and `Steps` | plan; review for a new or refused step; campaign for a park |
| subtasks create/rename/sequence | plan; review for new steps, with their `Steps` line |
| subtask state | plan (open), pair (done/drop), review (changes and new steps) |
| attachment on the card | pair, or the campaign's post-deploy re-capture, or the teammate without MCP |
| `Evidence` gallery | pair, or the campaign's post-deploy re-capture, or the teammate without MCP |
| `stage_id` + `state` | plan (sprint), pair (in progress; green dot at close, state only), review, archive (skip-review) |
| `Review` block | review |
| `spec.md`, `docs/records/` | pair |
| `docs/decisions/NNNN-<slug>.md` | archive, on approval |
| `1_done`, `docs/records/log.md` | archive |
| `user_ids` | the card only: creation, or the first write when it has none; never replaces another uid. Subtasks are created with an empty list and never assigned |
| `tag_ids` | plan at creation: `card_tag` + `card_tag_extra` + `agent`; `next:you` in the write that changes the next open step |

Never print a bare id — the uid on the identity line and a `uid <n>` in an assignee report are the
only exceptions: `p4 "<step>"`, `#14842 "<name>"`, `covers p4 "<step>"`. Every human-facing card
reference — chat, reports, Telegram separators and buttons — is `#<id> "<name>"`; holding only
the id (a callback, a queue line) makes loading the name a precondition of mentioning the card.
Tight spots (buttons) paraphrase the name to ≤6 words, like a step short name. Machine surfaces
are exempt and stay id-only: the journal, verdict queues, `callback_data`.
