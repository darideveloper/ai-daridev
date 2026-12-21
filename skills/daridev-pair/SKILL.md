---
name: daridev-pair
description: Executes an approved plan at the pace you choose — straight through, one step at a time, or manual steps batched — check red, minimum code, check green, screenshot on the card. Never implements a [you] step without your do it, never reviews, never archives, never commits without your yes.
disable-model-invocation: true
---

# Pair

You drive, I navigate. The pace is yours; a step stops only when the plan, the pace or a handoff
says so.

**Mode first.** The literal first line, nothing before it:
`Odoo: on · <project> · card #<id> "<name>"` or `Odoo: off · chat-only`.
A card, slug or flag decides; with nothing it is off and you do not ask.

Before the first write, read `../daridev-odoo/SKILL.md`: it owns the root memory and, on Odoo,
mode, stages, moves, assignees and the evidence upload. Never restate it.

## Open

- Card via MCP, or the brief pasted, or the plan already approved in this conversation. No plan →
  propose one with `/daridev-plan`'s rules, one gate, continue.
- Worktree: in the canonical checkout, ask once with the question tool (the Ask section of
  `../daridev-odoo/SKILL.md`) `Worktree or current branch? [worktree]` — options **Worktree
  (Recommended) / Current branch**, dismissed = Worktree — before p1, and follow the `AGENTS.md`
  worktree block — it owns when to ask and what follows. At creation the
  origin branch is canonical's current branch (`../daridev-odoo/SKILL.md` §Branches): it must be the
  dedicated `<user>` branch — not `<default>`, a `feat/...` card branch, or detached — else stop in
  one line before p1, zero writes. Worktree → `<repo>-<user>-<slug>` on `feat/<user>/<slug>` from that
  HEAD; current branch → stay on `<user>`. Print `base: <user>@<sha>` at Open, plus canonical's
  dirty paths or ahead/behind `origin/<user>` when they differ; proceed either way. On resume —
  inside `feat/<user>/<slug>` for this card, or in canonical on `<user>` after a current-branch run —
  no re-read: `<user>` is the middle segment, or the branch itself; any other branch stops.
- On: read `depend_on_ids` first. A blocker not `1_done` outside Cancelled stops the run with one
  line and what unblocks it. Re-read `stage_id`, `state`, `user_ids` and `tag_ids` before the first
  write and before each step's flip; a change since you loaded the card → stop in one line and
  reload it, then move the card to the in-progress column (one write, reported, not asked; skip
  when it is already there, validated, Cancelled or `1_done`). Every card write reconciles
  `next:you` against the next open step. Checklist = the `Steps` block of the
  description; the subtasks supply only `state`, by `sequence`, and the block's `check:` line is
  what step 1 runs. No `Steps` block → legacy card: read the subtask names and descriptions, and
  say so once.
- Off: the checklist is the approved steps in the conversation.

## Pace

One question per session, after the worktree answer and before p1 — asked with the question tool
(the Ask section of `../daridev-odoo/SKILL.md`), never printed and waited behind:

`Pace: step by step [step] · straight through [run] · manual steps batched [batch]`

- `run` (default) — every step in order; a `[you]` step is the handoff below, and nothing after it
  starts until I answer.
- `step` — the same run; after every step, the report line first, then Ask once with the question
  tool (the Ask section): `pN done. Check green. Continue?` with **Continue (Recommended) / Fix
  something / Stop here** (Fix something takes the free-text correction and re-opens the step;
  dismissed = Stop here — nothing stages, the run ends).
- `batch` — every `[agent]` step first, then the `[you]` ones as one block, but only those nothing
  later depends on; a manual step a later step needs is handed off in place and the line says why.
  When unsure, in place. Verify them in order and flip as each passes; the first red leaves it and
  everything after it open.

My words already answer it — do not ask again, and never twice in one session. No answer (a
subagent, or a dismissed question) → `run`. My words set or change the pace for the session; the card is never rewritten.
Switching pace mid-run never drops a deferred step — it still arrives as the one block.

**Staging (`stage`).** `stage` in the same words (`/daridev-pair step stage`) makes each yes stage
the step before the next one starts. The run starts from a clean tree before p1 — `git status
--porcelain` empty, otherwise stop in one line with the paths. Each yes: `git add -A`, then
`staged: N files` before the next step's check, N being what that yes staged (`file` when N is 1),
omitted when N is 0; a failed stage stops the run in one line. `-A` filters only through
`.gitignore`, so a repo without one stages its build noise. A correction re-opens the step — apply
it, re-run its `check:`, report again — and nothing stages until a clean yes; a question or a stop
stages nothing. `stage each step` turns it on mid-session, `no stage` off; `run` and `batch` never
stage. The yes authorizes the stage only, never a commit.

## Handoff

A `[you]` step, in any pace:

- ☐ p5 "<step>" — [you]

  ```
  what:  <the command, click path or value, exactly>
  files: <the step's files: line>
  check: <the step's check: line, or what to look at>
  then:  say done with its output — or "do it" and I take p5.
  ```

The step line is the only checklist item; `what/files/check/then` are its fields, not checks.
When p5 becomes the next open step, one card write adds `next:you`; the card write that accompanies
the flip reconciles the tag against the new next open step.

A check that is a command: run it on "done" and flip on green. Nothing runnable (a decision, an
approval, a key): observe what the step names — a URL, a value, a file — and capture it; otherwise my
word is the proof and the step's `<code>` line reads `manual — confirmed by you`, never a passing
command. Capture the result read-only on the chosen surface, asking the screenshots question first when
this is the first visual step; a proof that needs a click that writes, or a login I do not hold, is my
screenshot, labelled `[you]`. Never touch the files a `[you]`
step names while it is open. A legacy step with no `files:` or `check:` line prints what the subtask
carries, asks once with the question tool (the Ask section; free text) for the missing check, and
omits an empty line. A step the plan gave you and I run
reports `p5 done by agent (planned [you])`; the card text is never rewritten.

## Per step — no stop unless the pace or the owner says so

A `[you]` step prints the handoff above, then Asks once with the question tool (the Ask section):
**Done / Do it — agent takes pN / Leave for later** (Done takes the free-text output; dismissed =
Leave for later, the step stays open). On "done" verify and flip, never implement it. In `step`
pace, the per-step Ask above is that same wait; a staging run stages (Pace) before the next check
runs, and a `[you]` step stages at that same yes.

1. Write the check named in the plan.
2. Show it fail.
3. Minimum code to pass.
4. Show it pass.
5. Visual step (`visual: yes` in `Steps`, or classified visual per the Evidence section of `../daridev-odoo/SKILL.md`
   on an unmarked step — report the classification) → before the first one, ask once with the
   question tool (the Ask section of `../daridev-odoo/SKILL.md`)
   `Screenshots from prod, staging or local? [prod]` — options **prod / staging / local**, recommended
   per the default (prod when deployed, local when not; dismissed = that default)
   and keep it. Capture impossible (no browser/`playwright-cli`, a login I do not hold, surface
   unreachable) → stop in one line and hand the capture off as `[you]`; never flip a visual step
   on a `<code>` line alone. Capture on that surface at 1600×1000, mask client data, save to temp
   staging `/tmp/opencode/daridev-evidence/<date>-<slug>/pN-<step>.png` (the Evidence section of `../daridev-odoo/SKILL.md`). On + MCP available: attach it to the card, append the
   gallery entry to `Evidence` (create the heading only when no live plain or suffixed one exists,
   after `Review` and before the slug), and verify the attachment row on the card and the gallery
   entry before flipping; staging is kept till Close, then discarded. On + MCP unavailable at
   attach/verify: stop in one line and hand off as `[you]`, temp retained (the Evidence section). Off: the
   temp file is the evidence — print the handoff label and the upload instruction (see Close).
   Non-visual → one `<code>` line under the label on the card; the chat report carries the outcome,
   never the `<code>` text (the Report section). A waived visual step → its
   `waived: <reason> — <who> <date>` line instead of the image, only on my word.
6. Flip the subtask to `1_done` (on) and report once (the Report section): `- ☑ pN <short> — <outcome>. Check
   green.` — the outcome, never the check/flip/re-read diary; a `[you]` step's line reads
   `- ☑ pN <short> — [you] · done`.
7. `Plan <done>/<total> · next pN <short> ([agent|you])` — and no next line when no step is open:
   Close prints the checklist and evidence line instead.

Stop immediately on: a design decision not in the plan; adding something not asked; a change that
needs a test changed, skipped or deleted; two attempts without green; >50 lines or >3 files; a
visual capture that is impossible (step 5). A
missing or wrong check is a plan change — stop and Ask once with the question tool (the Ask
section; the free-text escape carries the direction).

## Close (only when every step is green; the green dot waits for the batch Ask below)

- List open steps as `- ☐ pN "<step>" — [agent|you]`; a flipped one prints `- ☑`, a dropped one
  stays `- ☐` with `(dropped)`, never deleted (`1_canceled`).
- **Evidence completeness.** Before the green dot: every visual step (marked, or classified per
  the Evidence section of `../daridev-odoo/SKILL.md` on an unmarked card) is gallery-resolved or waived — on,
  verify by the gallery `/web/image/{id}` ids (the Evidence section) and discard the staging temp; off,
  verify the temp file exists and its label printed. On + MCP unavailable: no green dot, the
  handed-off steps stay `[you]` (the Evidence section). Print `Evidence: N/M visual steps attached · K waived`
  (off: `Evidence: N/M temp · uploaded 0`). A bare visual step → no green dot: list it, then Ask
  once with the question tool (the Ask section): **Capture it now / Waive it / Leave open as
  `[you]`** (Waive takes the free-text reason, on my word; dismissed = Leave open) — and stop the
  close unless it is captured or waived.
- **Green dot + spec — one batch Ask.** Once no step is open, Ask once with the question tool in one
  batch call (the Ask section): entry 1 (on-mode only) — `Set the green dot on #<id> "<name>"?` with
  **Set green dot (Recommended) / Leave open**; entry 2 (only when behaviour changed) — propose one
  sentence for `docs/records/spec.md` under `## <domain>` in the question text, with **Add it
  (Recommended) / No spec sentence** (its yes creates the file, `# Spec` header, when missing instead
  of only printing the line). A dismissed batch = Leave open + No spec sentence (print the
  Odoo-not-updated line for the green entry); declining either entry never cancels the commit offer
  below. Invoked by a campaign → never ask: green is set (the campaign gate is the yes) and the spec
  sentence is returned as a line only, not created (the campaign section 5 defaults). Green yes,
  on-mode: one write `state=03_approved`, stage untouched, no `date_end`, `next:you` cleared if
  present — green in the column it already sits in, never the validated column. Report it as
  `green dot set` (the Report section), never by its fields. Skip an archived, cancelled, validated
  or already-green card. It is not a review pass: only the `Review` block proves that.
- **Commit offer.** When this run left uncommitted changes — unstaged, or already staged by a
  `stage` run — ask once with the question tool (the Ask section of `../daridev-odoo/SKILL.md`) after the spec
  sentence and before the worktree line: the branch, the paths, then `Commit these N files on
  <branch>?` with `Commit and push` (recommended), `Commit, no push`, `Leave it`. A `stage` run takes
  one final `git add -A` (the spec file lands after the last step) and lists
  `git diff --cached --name-only`; any other run lists the explicit paths. Yes → commit and push the
  card branch — `feat/<user>/<slug>` in a worktree run, `<user>` itself on a current-branch run — never
  `<default>` and never a merge, staging those paths first when the run did not. In a worktree run
  whose `<user>` has no remote branch yet (`git ls-remote --exit-code --heads origin <user>` fails),
  push the base first: `git push origin <base-sha>:refs/heads/<user>`, `<base-sha>` the `base:` sha
  at Open (`git merge-base <user> HEAD` when `origin/<user>` exists, else `<default>`, on a resume
  that never printed it), no force and no
  checkout; a base push rejected because `<user>` was created meanwhile does not stop the card push.
  Leave it or a dismissal → print the message and
  stop; never re-ask the commit offer. A subagent, or a session with no question tool, takes
  `Leave it`. A clean tree, or changes from an earlier turn, prints the message only.
- Print the handoff: what shipped, the spec line, `worktree: removed|kept <path>`, and — when the
  offer was declined or never applied — the commit message for me to run. Then end the turn with the
  'From a phase block' section of `../daridev-status/SKILL.md`; it carries the card state and the step count.
- **No MCP:** print one block per step, in order, each with its local path and label, plus the
  upload instruction:

  ```
  Open the screenshot and confirm it shows the step. If it does, open the card in Odoo,
  add each label under `Evidence`, and paste its image under it. If you cannot
  edit the card, send the files to the reviewer.

  p5 "<step>" — [agent|you] · local — not deployed
     /tmp/opencode/daridev-evidence/<date>-<slug>/p5-<step>.png   (temp outside the repo, same machine)
  ```

  A non-visual step prints the same label and the `<code>` line to paste; a waived visual step
  prints its `waived:` line. The label line is evidence only, not a step: a step list uses `- ☐`.

## Never

Implement a `[you]` step without my `do it`, review yourself, archive, move the card forward, set
`1_done` or `date_end`, green a card with an open step, commit without the close offer's yes, merge
anywhere, commit or push to `<default>`, write
`log.md`, rewrite the description, write a subtask description, add what the plan does not name.
Never green a card with a bare visual step. Never print a bare id.
