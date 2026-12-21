# Campaign

Audience: a team member running a batch of cards unattended.
Last verified: 2026-12-19

`/daridev-campaign` is the scheduler. It never implements and never reviews: subagents do, and one
closer serializes `<user>`. Promotion `<user>` → `main` is manual, yours, outside the skills — the
run parks for it. One invocation authorizes the writes in **The gate** and the local actions in **The
card loop**. A campaign is always Odoo-on; no `odoo_project` stops in one line.

## Inputs

```text
/daridev-campaign                          # list the in-progress column and ask
/daridev-campaign tags:Shell,Terminals
/daridev-campaign cards:#14842 "#14850"
/daridev-campaign fresh                     # ignore the journal
/daridev-campaign --dry-run cards:#<id>
/daridev-campaign --human cards:#14842    # Telegram gate, local surface, archive on your yes
```

- Selection is the cards the invocation names, in order. None named → list the in-progress column,
  excluding archived, cancelled, hidden subtasks, backlog and validated — plus journal-parked
  cards re-entering for their promotion check — and ask once. It never
  auto-starts a batch.
- `--parallel N` (default 4), `--max N` (default 10).
- `--dry-run` prints the pre-flight questions, the batch, the gate and every write, then stops with
  no Odoo write, branch, worktree or journal.
- A card owned by another uid is skipped and reported. A card whose next open step is `[you]` is a
  handoff: listed and skipped.
- Ready means every `depend_on_ids` blocker is `1_done` outside Cancelled; otherwise it prints
  `Blocked by #<id> "<name>" — <stage> · <state>`.
- A card with a brief and neither `Steps` nor subtasks is planned in pre-flight. A card with nothing
  to plan from parks as `- [ ] p1 Decide needs brief — [you]`. The batch is provisional until those
  plans exist.

## Pre-flight

Before any question: the canonical checkout on your dedicated `<user>` branch, clean, `<user>`
`pull --ff-only`-able, or stop before any work. Never pre-flight from a card worktree.

One round, then silence. Ask everything once, one entry per row, before the gate; after the answer
the run asks nothing until the report. Ask only what the block and the selection do not answer:

| Question | Default when unanswered |
|---|---|
| the resolved batch: ids and names | the selection as chosen |
| surface: `prod`, `staging` or `local` | `prod` when the `deploy_url` answer is not `skip`, else `local` |
| `deploy_url` and `deploy_expect` for `<repo>` | `skip` |

`surface` is one surface for the whole card; the captures and review’s probes both run on it. The
default follows the `deploy_url` answer: a `skip` run has nothing to deploy, so the app root is probed
and the surface is recorded unproven. Every answer worth keeping is printed as its block line.

`--human` asks neither surface nor `deploy_url`: the surface is fixed `local`, and the run stops
in one line before the gate when the root block lacks `dev_cmd` or the Telegram env file lacks its
token/chat id (see [The Telegram gate](#the-telegram-gate)).

## The gate

One table — card, next open step, owner, blockers, branch, worktree, and a park reason with no branch
— then one question with the question tool. Print the surface and the `deploy_url` (or `skip`). The
gate authorizes:

- moving each card to the in-progress column (`stage_id` + `state=01_in_progress`); a card already at
  `03_approved` keeps that state, and one re-entering from the validated column keeps its column;
- the pre-flight planner applying each plan — description, `Steps`, subtasks, `next:you`;
- flipping steps to `1_done`, attaching screenshots and appending or re-capturing the gallery,
  reconciling `next:you` against the new next open step and an empty `user_ids`;
- committing the worktree on `feat/<user>/<slug>`, pushing (with the conditional base push), fetching,
  rebasing onto `origin/<user>`, running the suite, `merge --ff-only` into `<user>` and pushing
  `<user>`; never merging, reverting or pushing `main`;
- once promotion to `main` is detected: waiting for the deploy (100s, then up to four probes of `deploy_url`, ~400s), re-capturing each
  visual step and running review’s probes on that surface; `skip` means no wait, the app root is
  probed, and there is no re-capture;
- the green dot in place at pair’s close; review’s validated move; review’s fail (`03→02`);
- archiving each green card (`state=1_done`, `date_end` when empty), then committing and pushing
  `log.md` (and an ADR) on `<user>` — it rides your next promotion;
- removing the card’s worktree and discarding its evidence temp folders after a successful archive.

It never skips review, waives evidence, archives drift, creates a visible `1_canceled`, runs a
destructive non-code step, `rm -rf`s a worktree, force-pushes, or touches a card from another
project. It parks instead. `--human` additionally authorizes the dev-server lifecycle, the
Telegram sends, creating the project topic, and starting/stopping the dispatch daemon; the
promotion bullet above never fires in that mode.

## The card loop

Subagents read the phase `SKILL.md` and `skills/daridev-odoo/SKILL.md`; they cannot invoke a skill
because every skill sets `disable-model-invocation: true`.

One worktree per card, `--parallel` in flight, one closer. Where the loop starts is the card’s entry.

1. **Implementer.** `worktree_create <repo>-<user>-<slug>`, `session_move` in, branch
   `feat/<user>/<slug>` from canonical's HEAD, run `/daridev-plan check --no-tests` on every card, then
   `/daridev-pair`. A card planned in pre-flight
   already carries its `Steps`. A plan change or a decision parks the card. A `[you]` step mid-card
   parks on that step. It returns `complete`, `blocked` or `partial`; anything but `complete` is
   parked, never integrated.
2. **Integrate.** Commit the worktree on `feat/<user>/<slug>`, push it, fetch, rebase onto
   `origin/<user>`, install only when needed, run the full suite. Conflict or red → park (`<user>`
   untouched). Then `merge --ff-only` into `<user>` and push `<user>`, record the sha and park
   `awaiting-promotion` — no deploy wait, re-capture, review or archive until you promote
   `<user>` → `main` and a later run detects it live (`git cherry main feat/<user>/<slug>` empty).
3. **Deploy wait and re-capture.** Only on a promoted card. 100s, then the `deploy_url` (HTTP 200, plus `deploy_expect` when
   declared); four attempts, ~400s. Exhausted → park that card only. Green → a capture subagent
   re-runs each visual step on that surface at 1600×1000, masked, under
   `flock /tmp/opencode/playwright.lock`, saves temp staging under
   `/tmp/opencode/daridev-evidence/<date>-<slug>/` (kept till cleanup, section 6), and replaces that
   step’s `Evidence` entry. A
   failed or unreproducible capture parks the card.
4. **Review.** A fresh subagent runs `/daridev-review` in campaign mode; it probes the surface and
   never asks. Approved → it adds the validated move. Changes requested → park
   `review-failed-on-main` (the verdict stays on the card; no revert, no reset, no agent write to
   `main`). You revert the promotion outside the skills; the card re-enters only when its patch has
   left `main` again. Three such parks, then it stays parked.
5. **Archive.** `/daridev-archive` on the card from the canonical checkout, never the card’s
   worktree; then commit and push `log.md` on `<user>` — it rides your next promotion. The worktree
   is removed only after a successful archive.
   Drift parks. A lasting decision found while implementing parks the card; found at archive, it
   parks the card before it closes — the answered step is the ADR approval.
6. **Clean up.** Stop any dev server, `git worktree remove`, `prune`, `branch -d` (merged only),
   `fetch -p`; an archived card's evidence temp folders (`/tmp/opencode/daridev-evidence/*-<slug>/`)
   are discarded. Parked cards keep their worktree and temp.
7. **Recompute.** The archive freed dependents; continue until nothing is ready, `--max` is reached,
   or three cards in a row end parked for a reason other than `awaiting-promotion`.

## The Telegram gate (`--human`)

`--human` replaces the promotion park with a human approval gate. The card loop runs as above
through integration into `<user>`, then diverges: no deploy wait, no prod re-capture. Instead the
scheduler raises the worktree dev server (`dev_cmd` with a free `PORT` recorded in the journal,
readiness probed at `dev_url`), a fresh subagent reviews against it (recorded
`pass · local — prod unproven`, permanently — you check prod yourself at promotion), the server
stops, and the card parks `awaiting-you`. A Telegram package carries every visual capture plus a
plain-words summary, the card link and the branch link, with ✅ Autorizar / 🔧 Correcciones /
⏸ Pausar buttons, posted into the project's forum topic in the «DariDev Gates» supergroup — one
topic per project, so simultaneous campaigns in different projects never mix.

Verdicts arrive through one dispatch daemon per machine (the Bot API allows a single
`getUpdates` consumer per token): it routes each answer by forum topic into a per-project queue
file, and the session wakes on a background watcher of its own queue. Verdicts apply only at
safe boundaries, never mid-step. Approve archives the card (the only path to
`1_done`, so dependents stay blocked until you say yes); fix text mirrors into `Steps` as yellow
steps and re-enters at the implementer with no round limit; pause parks only that card and
suppresses its single ~6h reminder. A verdict typed in the session counts exactly like one by
Telegram. The automation is deleted only when the `awaiting-you` queue empties, and the run
summary plus dead-run alerts are sent by Telegram too. Channel mechanics live in
`skills/daridev-telegram/SKILL.md`; config (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`) lives in
`~/.config/opencode/telegram-gate.env`, outside every repo.

## Park

A park is one `[you]` step:

```text
- [ ] pN Decide <blocker> — [you]
```

Its line in `Steps` carries what blocked it and how to unblock it; `sequence = index × 10`;
`display_in_project=False`; `next:you` when it is next. A card review failed keeps its
`02_changes_requested`; one parked at archive keeps its `03_approved`; those two add the step and
write no state. Any other card parks at `01_in_progress`. If the next open step is already `[you]`,
create nothing and only reconcile the tag. Every park is reported. A promotion park
(`awaiting-promotion`, `review-failed-on-main`) creates no step: journal + git state only.

## Journal

`/tmp/opencode/campaign/<repo>-<YYYYMMDD-HHMM>/` — `journal.jsonl` plus one `<slug>.json` per card.
Per card: state, id, slug, branch, worktree path, creation base sha, last integrated sha, park
state (`awaiting-promotion` / `review-failed-on-main`), deploy attempts, promotion-fail count
(carried across re-entries), strikes, park reason; plus the waiting-log count, carried across
runs until a promotion clears it. The last line is
`closed <iso> <archived>/<parked>`; without it the journal is live. Only the scheduler writes it;
never in the repo, never committed. One campaign per repo: a journal without its `closed` line
refuses a second run.

## Limits

- Three promotion-fail parks per card, counted across re-entries.
- 45 minutes of work per card, after which it parks; the deploy wait and capture pass excluded.
- `--max` cards per run.
- Three cards in a row ending parked for a reason other than `awaiting-promotion` stop the run; a
  card that does not park resets the count.

## Resume

Read the last closed journal of this repo. Archived cards are skipped; a parked card whose `[you]`
step is now `1_done` re-enters; a card from the validated column goes straight to archive; an
existing worktree is reused, a missing one recreated. Promotion is re-checked live each run —
fetch first, then one patch predicate (`git cherry origin/main <branch>` empty = promoted): a
promoted `awaiting-promotion` card continues at the deploy wait, an unpromoted one re-parks without
re-merging, and `review-failed-on-main` re-enters when that cherry leaves a patch again. `fresh`
ignores it.

## Report

```text
Campaign <repo> · <start> → <end> · <n>/<m> archived · <k> parked
| card | result | merge | deploy | evidence | worktree |
|---|---|---|---|---|---|
| #14842 "retry upload" | archived 1_done | a1b2c3d | ok 1/4 | p1..p4 | removed |
| #14850 "billing export" | parked [you] p5 | — | — | — | kept |
| #14860 "export fix" | parked awaiting-promotion | b2c3d4e -> dari | — | p1..p3 | kept |
Next: flip the [you] steps above; promote dari -> main (includes <k> log commits); archive <n> cards to unblock <list>.
```

## Sources

- `skills/daridev-campaign/SKILL.md` — the contract.
- `skills/daridev-telegram/SKILL.md` — the Telegram channel `--human` sends and polls through.
- [Skills](skills.md) — the inventory and when to use it.
- [Workflow](workflow.md) — the single-card flow it batch-runs.
