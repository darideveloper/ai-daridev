---
name: daridev-telegram
description: The Telegram channel every human gate shares — config outside the repo, evidence packages with approve/fix/pause buttons, and one-pass polling into verdicts. A helper, not a phase.
disable-model-invocation: true
---

# Telegram

Read this before any Telegram send or poll. The channel is the Bot API over HTTPS; the helper is
`scripts/tg.py` (stdlib only), resolved relative to this file. This skill owns the mechanics;
the caller (campaign `--human`) owns what a verdict does to a card.

## Config

- `~/.config/opencode/telegram-gate.env` holds `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`.
  Outside every repo, never committed, never printed. No token or no chat id → the send/poll
  stops in one line naming the missing key; never guess an id.
- Setup: `tg.py chat-id` lists chats that wrote to the bot; `--save` writes the first chat id
  into the env file. A chat with no `/start` does not appear.
- The token reaches the campaign poller (§Campaign `--human`) as automation `args`, never as a
  script argument on a shared command line beyond that.

## Send

- `tg.py send-text TEXT [--card ID]` — one message. `--card` attaches the inline keyboard:
  ✅ `tg:ap:<cardId>`, 🔧 `tg:fx:<cardId>`, ⏸ `tg:pz:<cardId>` (`callback_data` stays ≤64 bytes).
- `tg.py send-package --card ID --photo P --photo P [--caption TEXT] [--text TEXT]` — the
  evidence package: `sendMediaGroup` carries every visual step's capture (caption ≤1024 chars
  on the first photo carries the plain-words summary), then one follow-up `sendMessage`
  replies to the last photo with the same keyboard. Media groups take no `reply_markup` —
  the buttons always ride the follow-up.
- Captions name the step (`pN "<step>"`), never a bare id. The summary text is plain words —
  what the card must do — no field names, no states.
- A failed send reports the API error in one line and stops that package; the caller parks,
  never retries blind.

## Poll

- `tg.py poll --state PATH` — one `getUpdates` pass. The state file keeps `{offset}`; consumed
  updates are never re-read. Each callback is answered (`answerCallbackQuery`) so the button
  stops spinning, then emitted. Stdout is a JSON array; nothing else prints there.
- Verdict shape: `{"update_id", "kind": "callback"|"text", "card_id", "action", "text"}`.
  - Callback: `action` is `approve | fix | pause`, `card_id` from the button payload.
  - Text: `action` is `text`, `card_id` only when the text names `#<id>`; otherwise `null` —
    the caller applies the disambiguation rule (one pending card → that card; several → ask
    with a keyboard listing them). Free text is never classified here.
- Polling is not a subscription: no webhook, no daemon. The campaign poller (§Campaign
  `--human`) calls this shape on a one-minute automation; a settled session may also poll
  once by hand (smoke test, resume).

## Never

Print or commit the token or chat id. Send to a chat that is not the configured one. Consume
updates without emitting their verdicts. Classify free text into approve/fix here. Send a
package without its buttons message. Attach photos from the repo — evidence temp only.
