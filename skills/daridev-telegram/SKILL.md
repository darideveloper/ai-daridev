---
name: daridev-telegram
description: The Telegram channel every human gate shares — config outside the repo, evidence packages with approve/fix/pause buttons, forum topics per project, and one dispatch poller routing verdicts to per-project queues. A helper, not a phase.
disable-model-invocation: true
---

# Telegram

Read this before any Telegram send or poll. The channel is the Bot API over HTTPS; the helper is
`scripts/tg.py` (stdlib only), resolved relative to this file. This skill owns the mechanics;
the caller (campaign `--human`) owns what a verdict does to a card.

## Config

- `~/.config/opencode/telegram-gate.env` holds `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` (the
  private chat) and `TELEGRAM_GROUP_ID` (the forum supergroup, negative). Outside every repo,
  never committed, never printed. A missing key stops the send/poll in one line naming it.
- `~/.config/opencode/telegram-gate-topics.json` maps project slug → `{thread_id, name,
  icon_color}`, written by `topic-create`. Queue files live under `/tmp/opencode/gate/<slug>/`.
- Setup: `tg.py chat-id --save` after a `/start` in the private chat; `tg.py group-id --save`
  after any message in the group (the bot must be a member; converting a basic group to a
  supergroup changes the id — re-run discovery after a migration).
- The token reaches processes only through that env file. Never an `args` copy, never a prompt.

## Forum (default for `--human`)

- One supergroup with **Topics on**, the bot a **group admin with `can_manage_topics`** (an
  admin bot also receives every message, privacy mode notwithstanding). One topic per project:
  `tg.py topic-create --slug <repo-slug> --name "<Project>"` creates or reuses it and records
  the mapping. `TELEGRAM_GROUP_ID` absent → `--human` stops in pre-flight.
- Sends take `--thread <slug|id>`; the private chat (no thread) stays the fallback for smoke
  tests and manual polls. General-topic traffic routes to the `general` queue and is ignored
  by campaigns — verdicts live in project topics, where the buttons are.

## Send

- `tg.py send-text TEXT [--card ID] [--thread SLUG]` — one message. `--card` attaches the inline
  keyboard: ✅ `tg:ap:<cardId>`, 🔧 `tg:fx:<cardId>`, ⏸ `tg:pz:<cardId>` (`callback_data` ≤64 bytes).
- **Separator (V1, default with `--thread`):** before the package, one line in the same thread —
  `┈┈ 🟦 <TOPIC NAME> · #<cardId> "<card name>" ┈┈` (emoji from the topic's icon color) — and the
  buttons carry id + short name (`✅ #17407 "Footer and title"`). `--thread` with `--card`
  requires `--card-name` (the loaded card name); missing → fail fast, never a bare id
  (`../daridev-odoo/SKILL.md`: never print a bare id). `--no-separator` opts out of the line only.
  In the private chat (no thread) there is never a separator.
- **Inline feedback (the `--human` default):** inline buttons are per-message, so topics never
  mix. On tap, the dispatcher edits *that* message's keyboard (option B): the chosen button gets
  `disabled` + `✓`, the rest `disabled` too — greyed, inert, no double vote; the text is
  untouched. If a client rejects `disabled`, it retries without the field (chosen keeps `✓`).
  Sends register `message_id ↔ {card_id, card_name}` in the runtime registry so the edit can
  carry the name; a callback whose message text already names the card needs no registry hit.
- **Reply keyboard (alternative):** `send-package --reply-keyboard` puts the buttons on the chat's
  reply keyboard instead — a tap *is* the user's own message in the topic
  (`✅ 🟩 #17416 "[DEMO1] Footer and heading"`), persistent by construction, never a bare id.
  One keyboard per chat (latest wins, all topics share it) — `--also-card "id|emoji|name"` adds
  other awaiting cards. On a 🔧 tap — inline callback or button-text — the dispatcher answers
  with a ForceReply prompt naming the card and the correction arrives quoting it
  (`via: force_reply`, routed by the prompt registry); `send-text --force-reply --card` from
  the scheduler registers the same way. Close
  the batch with `tg.py keyboard-remove --thread SLUG`.
- **Singles (A1+, default for `--human` multi-capture packages):** `send-package --singles`
  sends one `sendPhoto` per capture instead of an album — full width, own caption
  (`pN [i/n] <phase> — <what to check>`). A step header (`━━ pN <title> ━━`, from
  `--step-header "pN|Title"`) precedes each step's first capture; the follow-up text+buttons
  replies to the last photo. Relation foto↔subtarea is caption prefix + step header, never
  position alone. A failure mid-package rolls back everything it sent (separator included) —
  a retry never duplicates separators or headers in the topic.
- `tg.py send-package --card ID --photo P [--thread SLUG]` — the evidence package:
  `sendMediaGroup` carries every visual step's capture (caption ≤1024 chars on the first photo;
  `--photo-caption` repeated gives one caption per photo — the multi-capture album shape), then
  one follow-up `sendMessage` replies to the last photo with the same keyboard, in the
  same thread. Media groups take no `reply_markup` — buttons always ride the follow-up.
  With `--odoo-base <instance-url>` the follow-up gains the canonical card link
  `<base>/web#id=<cardId>&model=project.task&view_type=form` appended itself — a bare
  `/web#id=` opens the board, never the record.
- Captions name the step (`pN "<step>"`), never a bare id. The summary text is plain words —
  what the card must do — no field names, no states.
- A failed send reports the API error in one line and stops that package; the caller parks,
  never retries blind.

## Poll and dispatch

Telegram allows **one** `getUpdates` consumer per token. Two shapes, never both at once:

- **Poll (one-shot, manual/smoke):** `tg.py poll --state PATH` — one pass; consumed updates are
  never re-read; each callback is answered (`answerCallbackQuery`). Stdout is a JSON array.
- **Dispatch (the campaign path):** `tg.py dispatch-start` spawns the daemon (`dispatch-stop`
  ends it; pidfile `/tmp/opencode/gate/dispatch.pid`). It long-polls, answers callbacks, and
  routes each verdict by `message_thread_id` → slug into `/tmp/opencode/gate/<slug>/queue.jsonl`
  (unmapped group threads → `general`, the private chat → `private`). The offset lives in
  `~/.config/opencode/telegram-gate-state.json`. Start it before the first package of a run;
  stop it when no `awaiting-you` card remains in any live journal. A second poller on the same
  token (another session, another machine) steals verdicts — never run one.
- Verdict shape: `{"update_id", "kind", "via", "card_id", "action", "text", "chat_id", "thread_id"}`.
  `via` is `callback` (inline tap), `keyboard` (reply-keyboard tap — the text *is* the verdict,
  action read from its leading ✅/🔧/⏸ and `#<id>`), `force_reply` (correction quoting the
  dispatcher's prompt, card from the registry), or `text`. Other text carries `card_id` only when
  it names `#<id>`; free text is never classified here — the caller applies
  the disambiguation rule (one pending card in that topic → that card; several → reply in the
  topic listing the awaiting cards and ask for the `#<id>`).
- A campaign waits on its queue with a background shell loop (size growth → wake); it drains
  and truncates its own queue file at safe boundaries (§Campaign `--human`). Consumers never
  touch the dispatcher's offset.

## Never

Print or commit the token or any chat id. Send to a chat that is not the configured one. Run a
second `getUpdates` consumer while dispatch runs. Consume updates without emitting/routing
their verdicts. Classify free text into approve/fix here. Send a package without its buttons
message, or outside its project topic when a forum is configured. Attach photos from the repo —
evidence temp only.
