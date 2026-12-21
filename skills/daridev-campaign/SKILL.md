---
name: daridev-campaign
description: Runs the daridev flow unattended over a batch of cards — one worktree per card, plan, pair, integrate to `<user>`, park for your promotion to main, then deploy, review, archive, and park what needs me. `--human` swaps the promotion park for a Telegram approval gate on the local dev server. Never merges to main, skips review or waives evidence.
disable-model-invocation: true
---

# Campaign

You are the scheduler. You never implement and never review: subagents do, and one closer
serializes `<user>`. Promotion `<user>` → `<default>` is yours, manual, outside the skills; the run
parks for it (section 6). One invocation authorizes every write in section 2 and the local actions section 4 names — that
is the point, so the gate is printed once and then it runs.

**`--human`.** The declared exception to "then it runs": after the agent's own review passes on the
worktree dev server, the card parks `awaiting-you` (§3) and a Telegram package
(`../daridev-telegram/SKILL.md`) asks for your verdict; only an approve archives (§4). The
promotion machinery (deploy wait, re-capture, review on prod) never runs in this mode — you
promote and check prod yourself. Your answer in this session counts exactly like one by Telegram.

**Mode first.** The literal first line: `Odoo: on · <project>`. A campaign is always on; no
`odoo_project` → stop in one line.

## 1. Inputs and selection

```
/daridev-campaign                          # list the in-progress column and ask
/daridev-campaign tags:Shell,Terminals
/daridev-campaign cards:#14842 "#14850"
/daridev-campaign fresh                     # ignore the journal
/daridev-campaign --dry-run cards:#<id>
/daridev-campaign --human cards:#14842    # Telegram gate, local surface, archivar on your yes
```

- Selection = the cards the invocation names — ids or a tag filter — in order. None named → list
  the in-progress column
  (`limit`/`offset`, paging with `offset` until the column is exhausted, excluding archived,
  canceled, hidden subtasks, backlog and validated, except a parked card whose `[you]` step is now
  `1_done` and a journal-parked card re-entering per §6) then Ask once with the question tool (the Ask section of `../daridev-odoo/SKILL.md`): top subset
(first 4 by relevance) as options plus the free-text escape for `#id`s/tags (dismissed = no
selection made: stop). Never auto-start a batch.
- Read the last journal (§3) before selection: journal-parked cards (`awaiting-promotion`,
  `review-failed-on-main`) join the batch for their §6 check even when unnamed — entry order in §4
  puts them first, and an unpromoted one is only re-parked and reported, never reviewed. In
  `--human`, `awaiting-you` cards join the same way and wait for their verdict (§4, §6).
- Skip a card whose `user_ids` holds a uid other than this session's, and report it as
  `#<id> "<name>" · owned by uid <n>`: read `user_ids` with the selection; the uid is
  `odoo_connection_info`'s (the Mode section of `../daridev-odoo/SKILL.md`). `<user>` here is always the
  scheduler-operator's own branch: teammates' cards are worked by manual `pair` in their own
  checkouts, never integrated from yours.
- A card whose next open step is `[you]` is a handoff: list it and skip,
  `#<id> "<name>" · handoff pN "<step>" ([you])`. A card with subtasks but no
  `Steps` is legacy: backfill it from them (section 2). A card with a brief and neither is planned in
  pre-flight. A card with nothing to plan from — no `Steps`, no subtasks, and no brief (a problem
  statement plus acceptance criteria, in any language, literal headings not required) —
  parks (section 6) as `- [ ] p1 Decide needs brief — [you]`; never a silent skip, never an invented step.
  The batch is provisional until those pre-flight plans exist: a card whose plan parks leaves it.
- Ready = every `depend_on_ids` blocker is `1_done` outside Cancelled. Otherwise print
  `Blocked by #<id> "<name>" — <stage> · <state>`.
- `--parallel N` (default 4), `--max N` (default 10). `--dry-run` prints the pre-flight questions
  with their defaults, the batch, the gate those defaults build and every write, then stops with no
  Odoo write, branch, worktree or journal.
- `fresh` refuses when a selected slug already has a sibling worktree.

### Pre-flight — one round, then silence

Ask everything once, in one question call (the Ask section of `../daridev-odoo/SKILL.md`) — one entry per row —
before the gate; after the answer the run asks nothing until the report. Every question carries its default and an unanswered question takes it. Ask only what
the root block and the selection do not already answer:

| Question | Default when unanswered |
|---|---|
| the resolved batch: ids and names | the selection as chosen |
| surface: `prod`, `staging` or `local` | `prod` when the `deploy_url` answer is not `skip`, else `local` |
| `deploy_url` and `deploy_expect` for `<repo>` | `skip` |

`surface` is one surface for the whole card — the captures and review's probes both run on it;
review's verdict records it (`pass · <surface>`, `pass · local — prod unproven` when nothing was
deployed) and the gate prints it. The default follows the `deploy_url` answer: a `skip` run has
nothing to deploy, so the app root is probed and the surface is recorded unproven. Every answer
worth keeping is printed as its root block line.

`--human` asks neither surface nor `deploy_url`: the surface is `local`, fixed, and the run stops
in one line before the gate when the root block lacks `dev_cmd` (`../daridev-odoo/SKILL.md`
§Config) or when `~/.config/opencode/telegram-gate.env` lacks the token or the group id
(`../daridev-telegram/SKILL.md` §Config, §Forum).

Each card with a brief and neither `Steps` nor subtasks is planned by a subagent running
`/daridev-plan` card mode up to its gate — text only, no write — against the pre-flight canonical (`<user>`)
checkout, since no worktree exists yet (section 4.1). The gate prints those briefs; once it is answered the
same subagent applies them — description, `Steps`, subtasks — and never the stage or state (section 2). A
card with nothing to plan from is a park (section 6), never an invented plan.

## 2. The gate

One table — card, next open step with the brief of a card planned in pre-flight, owner, blockers,
branch, worktree, and a park reason (a journal-parked card names its park state and branch) — then
one question with the question tool (the Ask section). Print the surface and the `deploy_url` (or
`skip`) the run will use; `--human` prints
`surface: local · Telegram gate` instead. Authorized: the
writes below, plus every local action section 4 names — worktree create and remove, session move, install,
dev-server start/stop and readiness probe (`--human` only), prune, `branch -d`, `fetch -p`, evidence temp discard (section 4.6) —
and nothing else:

- move each card to the in-progress column (`stage_id` + `state=01_in_progress`); a card already at
  `03_approved` keeps that state, and one re-entering from the validated column keeps its column; a
  journal-parked card is moved only when its §6 check lets it re-enter;
- the planner applies each plan generated in pre-flight — description, `Steps`, subtasks, the
  `next:you` tag — once the
  gate is answered; the column move is this gate's, never the plan's; the plan check applies its
  description and subtask updates, including a legacy card's `Steps` backfill;
- flip steps to `1_done`, attach screenshots to the card and append or re-capture the evidence
  gallery, create the hidden park step and mirror its line into `Steps`, reconcile `next:you`
  against the new next open step and an empty `user_ids`;
- commit the worktree on `feat/<user>/<slug>`, push it (pair's conditional base push when `origin/<user>`
  is absent), fetch, rebase onto `origin/<user>`, run the suite, `merge --ff-only` into `<user>` and
  push `<user>`; never merge, revert or push `<default>`;
- once promotion to `<default>` is detected (§6): wait for the deploy (100s, then up to four probes of
  `deploy_url`, ~400s), re-capture each visual step on that surface, and run review's probes on it.
  In `--human` this bullet never fires: review runs on the dev server before the package (§4), no
  deploy is waited on, and no step is re-captured on prod;
- `--human` only: create/reuse this project's forum topic and ensure the dispatch daemon runs
  (§6, `../daridev-telegram/SKILL.md` §Forum), start the worktree dev server (`dev_cmd`, free
  port recorded in §3), probe `dev_url` until ready, send each ready card's package into the
  topic, watch the project queue for verdicts, send the run summary and any dead-run alert by
  Telegram (§7);
- write the green dot in place at pair's close — green means built, awaiting validation — then let
  review add the validated move; review's fail is the only `03→02` write, on the card
  and its failing steps, and the park keeps it;
- archive each green card (`state=1_done`, `date_end` when empty), then commit and push `log.md` (and
  an ADR) on `<user>` — it rides your next promotion to `<default>`;
- remove the card's worktree after a successful archive.

**Never**: any write to `<default>`, `1_canceled` on a visible card, waivers, `archive anyway`, skip review, a destructive
non-code step, `rm -rf` a worktree, a force-push, a card from another project. Park instead.

## 3. Journal

`/tmp/opencode/campaign/<repo>-<YYYYMMDD-HHMM>/` — `journal.jsonl` plus one `<slug>.json` per card.
Per card: state, id, slug, branch `feat/<user>/<slug>`, worktree path, creation base sha (canonical
HEAD when the worktree was created), last integrated sha, park state
(`awaiting-promotion` + integrated sha, or `review-failed-on-main`), deploy attempts,
promotion-fail count (carried across re-entries), strikes, park reason; the waiting-log count
(carried across runs: +1 per archived card, cleared when a promotion is detected). Last line
`closed <iso> <archived>/<parked>`; without
it the journal is live. Only the scheduler writes it; never in the repo, never committed.

`--human` adds park state `awaiting-you` (plus dev-server port, package `sentAt`, `reminded`,
paused flag and fix-round count): the verdict, not a promotion, releases the card. Its park is
journal + git state only, like the promotion parks — no step, `next:you` untouched (§6).

## 4. Card loop

One worktree per card, `--parallel` in flight, one closer. The card's own skills still decide what a
step means. Child results are relayed in the Report shape (sections 4.1 and 7) — short lines, outcomes only, no
mode/identity reprints (the scheduler printed both once); a deviation is labeled in one line. Where
the loop starts is the card's entry, journal first: journal-parked
`awaiting-promotion` → 3 when promotion is detected (section 6), else it re-parks; `review-failed-on-main`
→ 1 only once its patch has left `<default>` (section 6), else it stays parked; then `03_approved` in the
in-progress column → 4; parked at archive in the validated column → 5; anything else → 1.
`--human` entry instead: journal-parked `awaiting-you` stays parked until a verdict lands (section 6) —
approve → 5, fix → 1 with its yellows (section 4a), pause → stays parked, reminded suppressed; a card at
`03_approved` in the validated column whose verdict already approved → 5 directly.

1. **Implementer** (up to the ready set): `worktree_create <repo>-<user>-<slug>` with an explicit
   name (shell `git worktree add` only for a specific base, sibling only), `session_move` in,
   branch `feat/<user>/<slug>` from canonical's HEAD — record that sha as the card's creation base
   sha (§3) — run `/daridev-plan check --no-tests` on every card (code-only, no gate; the
   campaign gate authorizes) then `/daridev-pair`. A card planned in pre-flight already carries the
   `Steps` the gate printed: the check re-reads the plan, the implementer never plans. A plan change
   parks the card, naming the change the next run's plan check applies (section 2); a decision parks the
   card. It returns `complete`, `blocked` or `partial`, the steps it flipped, the evidence
   completeness (pair's Close line; a bare visual step makes it `partial`, parked below; temp
   staging is kept till section 4.6 cleanup, not discarded at this subagent's close), the
   spec/decision lines and the worktree — clean or dirty, never committed. Anything but `complete`
   is parked, never integrated. A `[you]` step mid-card parks on that step, no new one.
2. **Integrate** (the scheduler): commit the worktree on `feat/<user>/<slug>`, push it (push
   `<creation-base-sha>:refs/heads/<user>` first when `origin/<user>` is absent — exactly the §3
   sha, never a merge-base guess), fetch, rebase onto `origin/<user>`,
   install only when needed, run the full suite. Conflict or red → park, `<user>` untouched. Then
   `merge --ff-only` into `<user>` in canonical and push `<user>`. Record the integrated sha and
   park `awaiting-promotion`: no deploy wait, re-capture, review or archive until you promote
   `<user>` → `<default>` and a later run detects it (§6). In `--human` there is no promotion
   park here: the dev server rises, review runs, and the package asks (§4a).
3. **Wait for the deploy, then re-capture:** only on a promoted card (§6); never in `--human`. 100s, then the `deploy_url` asked at pre-flight
   (HTTP 200, plus `deploy_expect` when declared); `skip` → no wait, probe the app root, no
   re-capture. Four attempts, ~400s; exhausted → park that card only. Green → a capture subagent
   re-runs each visual step on that surface at 1600×1000, masked, under
   `flock /tmp/opencode/playwright.lock`, saves temp staging under
   `/tmp/opencode/daridev-evidence/<date>-<slug>/` (the Evidence section of `../daridev-odoo/SKILL.md`; kept
   till section 4.6 cleanup), and replaces that step's `Evidence` entry
   (`../daridev-odoo/SKILL.md`: a re-capture replaces it, the old attachment stays as history). A
   capture that fails or cannot reproduce the step parks the card — the capture is the proof, not a
   label. A visual step still bare after re-capture parks the card; campaign never writes a
   `waived:` line or "archive anyway" — those exist only in the manual flow (the Evidence section).
4. **Review:** a fresh subagent runs `/daridev-review` in campaign mode — it probes the surface and
   never asks; `skip` probes the app root and takes review's not-deployed branch (`surface: local —
   prod unproven`, never a FAIL for a missing deploy) — with the gallery already re-captured unless
   the run is `skip`; review never captures. Approved → it adds the validated move.
   Changes requested → park `review-failed-on-main`: the verdict stays on the card, no revert, no
   reset, no write to `<default>` by the agent — you revert the promotion (and the `<user>`
   commits) outside the skills; the card re-enters at 1 only when its patch has left `<default>`
   again (§6), with the findings. Three such parks per card, then it stays parked.
   In `--human` the same review runs before any notification, on the worktree dev server: start it
   (`dev_cmd` with `PORT=<free port recorded in §3>`, probe `dev_url` with `{port}` substituted
   until ready), review probes that surface (recorded `pass · local — prod unproven`,
   permanently in this mode), then the server stops (§6). Changes requested → the findings go
   back to the implementer (re-enter 1 → 2 → dev server → 4) with no revert and no reset; three
   consecutive review fails on one card park it `[you]` (§6). Approved → §4a.
4a. **`--human` package and verdict.** Stop the dev server, then send the package
   (`../daridev-telegram/SKILL.md` §Send): every visual step's capture from staging, the
   plain-words summary (Problem + Done when, no field names), the card link via `--odoo-base`
   (canonical record URL, `../daridev-telegram/SKILL.md` §Send), and the branch link,
   with `--card-name` from the loaded card (never a bare id, `../daridev-odoo/SKILL.md`), inline
   buttons whose tap disables the chosen one in place (`../daridev-telegram/SKILL.md` §Send),
   captures as numbered singles under per-step headers (`--singles`)
   — then park `awaiting-you` with `sentAt` in §3. Verdicts land only at safe boundaries (§6):
   - **approve** (button, or a session message naming the card and the yes) → step 5.
   - **fix + text** (the dispatcher prompts for the text quoting the package,
     `../daridev-telegram/SKILL.md` §Send) → the card returns to in-progress with `02_changes_requested`; the text
     mirrors into `Steps` as new/refused yellow steps (one per instruction line), exactly as a
     review fail does, and the round counter in §3 increments. Re-enter at 1; rounds are
     unlimited. Each new package carries **all** visual captures again.
   - **pause** → `paused` in §3, reminders suppressed; the card re-enters only on a later
     approve/fix. Nothing else in the run stops.
   - **ambiguous text** (several cards awaiting in this topic, no `#<id>`) → reply in the topic
     listing the awaiting cards and asking for the `#<id>`; the card stays parked (§6).
5. **Archive:** `/daridev-archive` on the card from the canonical checkout, never the card's
   worktree — its `log.md` append belongs to the repo root; then `docs: archive <slug>` on `<user>`
   and push — the log (and any ADR) rides your next promotion, never a commit by the agent on
   `<default>`. The worktree is removed only after a successful archive.
   Never archive drift; park it. A lasting decision found while implementing parks the card on that
   step; found at archive, it parks the card before it closes — green kept, a hidden `[you]` step
   naming the decision. The re-entry closes it, and the answered step is the ADR approval, so
   archive writes it. Campaign never writes an ADR on its own.
6. **Clean up:** stop any dev server, `git worktree remove`, `prune`, `branch -d` (merged only),
   `fetch -p`; an archived card's temp folders `/tmp/opencode/daridev-evidence/*-<slug>/` are
   discarded (exact slug suffix only). Parked cards keep their worktree and temp.
7. **Recompute the ready set** — the archive freed dependents — and continue until nothing is
   ready, `--max` is reached, or three cards in a row end parked for a reason other than
   `awaiting-promotion`. In `--human`, `awaiting-you` likewise never counts toward that stop: it
   waits on the human, not on a failure.

## 5. Deviations from the single-card skills

| Skill | Single card | Campaign |
|---|---|---|
| pair | one gate per phase, waits for me, asks the capture surface | the gate is section 2 and pre-flight fixed the surface; the plan is re-checked against the code; never asks — answers `run` without asking, and a `[you]` step returns partial and parks |
| pair close | green only when I say yes, column untouched | green at close = built, awaiting validation; the gate in section 2 is the yes and the `Review` block is the proof |
| review | moves only with my approval | its write is the section 2 authorization; it probes the pre-flight surface, not its campaign default of prod |
| review (`--human`) | moves only with my approval | probes the dev server and never asks; pass records `local — prod unproven` permanently, then section 4a parks `awaiting-you` |
| archive | waits for my yes, asks about the decision | automatic when green and proven; drift parks; the answered park step is the answer, so it asks nothing and writes the ADR that step names; its log commit lands on `<user>`, pending promotion |
| archive (`--human`) | waits for my yes, asks about the decision | the approve verdict (Telegram or session) is the yes; fix rounds are unlimited; no deploy, re-capture or promotion machinery runs |
| gates in subagents | each phase gate is a question-tool Ask; dismissed write gates write nothing | never ask — this gate already answered: pace `run` (dismissed too), surface = pre-flight, step-yes skipped, a `[you]` step returns partial and parks, green set at pair close, spec returns the line only and never creates `spec.md`, review applies its verdict, archive follow-up dropped (a lasting decision parks instead) |
| all | never commit, never merge | branch commits, the merge into `<user>` and `log.md` belong here; `<default>` is promoted to only by you, and the run parks for it |
| all | moves only when I ask | the invocation is the turn |

Everything else — evidence shape, assignees, step states, one write per move, no bare ids, the root
— is unchanged and owned by the phases and the contract.

## 6. Rules

- **Subagents read, never invoke.** `disable-model-invocation` keeps every phase out of a subagent's
  skill tool, so `/daridev-<phase>` in a subagent prompt is a file to read, not a command to run:
  the prompt carries the absolute paths of the phase's `SKILL.md` and of `daridev-odoo/SKILL.md`,
  says the skill cannot be invoked, and says to follow them exactly. A prompt without those paths
  hands the subagent a stub it cannot resolve, and it invents the writes the phase owns.
- **One campaign per repo.** A journal without its `closed` line → refuse in one line.
- **Pre-flight `<user>`, before the questions.** The canonical checkout on the dedicated `<user>`
  branch (`../daridev-odoo/SKILL.md` §Branches), clean, `<user>` `pull --ff-only`-able, or stop
  before any work. Never pre-flight from a card worktree.
- **Park** = one `[you]` step `- [ ] pN Decide <blocker> — [you]`, its line in `Steps` carrying what
  blocked it and how to unblock, `sequence = index × 10`, `display_in_project=False`, plus
  `next:you` when that step is next — one write. A card review failed keeps its
  `02_changes_requested`, and one parked at archive keeps its `03_approved`: for those two the park
  adds the step and writes no state. Any other card parks at `01_in_progress`. If the next open step
  is already `[you]`, create nothing and only reconcile the tag. Every park is reported. A promotion
  park (`awaiting-promotion`, `review-failed-on-main`) is journal + git state only: no step is
  created, `next:you` is untouched, and §7 reports it. `--human`'s `awaiting-you` park is
  journal + git state only in the same way.
- **Limits:** three promotion-fail parks per card, counted across re-entries and kept in the
  journal; 45 minutes
  of work per card, after which it parks, the deploy wait and the capture pass excluded (in
  `--human`, the dev-server review+capture pass is excluded the same way); `--max`
  cards per run; three cards in a row ending parked for a reason other than `awaiting-promotion`
  stop the run, and a card that does not park
  resets the count.
- **`--human` dispatch.** Verdicts arrive through the one dispatch daemon
  (`../daridev-telegram/SKILL.md` §Poll and dispatch), never a per-session automation: at the
  gate, `topic-create` for this repo's slug and `dispatch-start` if the pidfile is dead. The
  daemon routes by topic into `/tmp/opencode/gate/<slug>/queue.jsonl`; this session wakes on a
  background watcher of that file's growth, drains it at safe boundaries, and truncates only
  what it consumed. The single ~6h reminder is its own note here: the watcher also fires on the
  deadline (`sentAt` in §3, `reminded` per card; paused cards never remind when the watcher
  wakes on size alone — the deadline wake is a timer the scheduler arms per awaiting card).
  Stop the daemon only when no live journal of any run still has `awaiting-you` cards; a
  verdict that arrives after this journal closed is reported in one line, never applied blind.
  Two dispatchers on one token steal each other's verdicts — the pidfile is the lock.
- **`--human` verdicts land at safe boundaries.** A verdict never interrupts a step in flight
  (pair, integrate, dev-server review, capture); it queues and applies between cards or
  between §4 steps. A session message naming card and verdict applies exactly like its
  Telegram twin — same handler, same journal.
- **Resume:** read the last closed journal of this repo; archived cards are skipped, a parked card
  whose `[you]` step is now `1_done` re-enters — its `02_changes_requested` is cleared by the gate's
  move to the in-progress column (section 2) and pair fixes the yellow steps, while one re-entering from
  the validated column goes straight to archive (section 4) — an existing worktree is reused, a missing one
  is recreated. Promotion is re-checked live, never from a mark you make — fetch first, then one
  predicate for both parks: promoted when `git cherry origin/<default> feat/<user>/<slug>` leaves
  no patch. `awaiting-promotion` then continues at section 4 step 3, else it parks again without
  re-merging; `review-failed-on-main` re-enters at section 4 step 1 when that cherry leaves a patch.
  `fresh` ignores it.
- Never write a card's description beyond the plan check's block, a plan generated in pre-flight,
  the evidence gallery and a park's line (all covered by section 2), never touch cards the run did not
  select, never write above the root.

## 7. Report

```
Campaign <repo> · <start> → <end> · <n>/<m> archived · <k> parked
| card | result | merge | deploy | evidence | worktree |
|---|---|---|---|---|---|
| #14842 "retry upload" | archived 1_done | a1b2c3d | ok 1/4 | p1..p4 | removed |
| #14850 "billing export" | parked [you] p5 | — | — | — | kept |
| #14860 "export fix" | parked awaiting-promotion | b2c3d4e -> dari | — | p1..p3 | kept |
Next: flip the [you] steps above; promote dari -> main (includes <k> log commits); archive <n> cards to unblock <list>.
```

`--human` rows read `parked awaiting-you` (merge = integrated sha into `<user>`, deploy = `—`);
the same table is sent by Telegram at close (`send-text`), plus an immediate alert when the run
dies abnormally — three parks in a row, a red suite that parks its card, or Odoo unreachable.

## Always

- **Root.** Nearest `AGENTS.md` with `<!-- daridev:start -->`; `docs/records/` is relative to it.
- **Mode.** Always on: no `odoo_project` → stop in one line.
- **Contract.** Read `../daridev-odoo/SKILL.md` and follow it; never restate it. In `--human`
  also read `../daridev-telegram/SKILL.md` — it owns the channel; never restate it here.
- **Odoo unavailable** → print the plan and every write, then stop.
- UI is validated with `playwright-cli`, every capture under `flock /tmp/opencode/playwright.lock`.
