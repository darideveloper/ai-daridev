#!/usr/bin/env python3
"""Telegram gate helper for daridev --human sessions.

Stdlib only. Reads ~/.config/opencode/telegram-gate.env (TELEGRAM_BOT_TOKEN,
TELEGRAM_CHAT_ID); never reads the repo, never prints the token.

Subcommands:
  chat-id [--save]                      list chats that wrote to the bot; --save writes TELEGRAM_CHAT_ID
  send-text TEXT [--card ID]            plain message; --card adds approve/fix/pause buttons
  send-package --card ID --photo P...   media group of photos + follow-up message with buttons
  poll --state PATH                     one getUpdates pass -> verdict JSON array on stdout
"""
import argparse
import json
import mimetypes
import os
import re
import sys
import urllib.request
import uuid

ENV_PATH = os.path.expanduser("~/.config/opencode/telegram-gate.env")
API = "https://api.telegram.org/bot{token}/{method}"


def load_env():
    env = {}
    try:
        with open(ENV_PATH) as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, val = line.partition("=")
                env[key.strip()] = val.strip().strip('"').strip("'")
    except FileNotFoundError:
        pass
    return env


def api(token, method, payload=None, files=None):
    url = API.format(token=token, method=method)
    if files:
        boundary = "----tg" + uuid.uuid4().hex
        body = b""
        for name, value in (payload or {}).items():
            body += f"--{boundary}\r\n".encode()
            body += f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode()
            body += f"{value}\r\n".encode()
        for field, path in files:
            ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
            with open(path, "rb") as fh:
                data = fh.read()
            body += f"--{boundary}\r\n".encode()
            body += f'Content-Disposition: form-data; name="{field}"; filename="{os.path.basename(path)}"\r\n'.encode()
            body += f"Content-Type: {ctype}\r\n\r\n".encode()
            body += data + b"\r\n"
        body += f"--{boundary}--\r\n".encode()
        req = urllib.request.Request(url, data=body, headers={
            "Content-Type": f"multipart/form-data; boundary={boundary}"})
    else:
        data = json.dumps(payload or {}).encode()
        req = urllib.request.Request(url, data=data, headers={
            "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def buttons(card_id):
    return {"inline_keyboard": [[
        {"text": "✅ Autorizar", "callback_data": f"tg:ap:{card_id}"},
        {"text": "🔧 Correcciones", "callback_data": f"tg:fx:{card_id}"},
        {"text": "⏸ Pausar", "callback_data": f"tg:pz:{card_id}"},
    ]]}


def need_token(env):
    token = env.get("TELEGRAM_BOT_TOKEN", "")
    if not token:
        sys.exit(f"tg: no TELEGRAM_BOT_TOKEN in {ENV_PATH}")
    return token


def need_chat(env, override=None):
    chat = override or env.get("TELEGRAM_CHAT_ID", "")
    if not chat:
        sys.exit("tg: no TELEGRAM_CHAT_ID (run: tg.py chat-id --save after writing /start to the bot)")
    return chat


def cmd_chat_id(args):
    env = load_env()
    token = need_token(env)
    res = api(token, "getUpdates", {"limit": 100})
    seen = {}
    for upd in res.get("result", []):
        msg = upd.get("message") or (upd.get("callback_query") or {}).get("message") or {}
        chat = msg.get("chat") or {}
        if chat.get("id") is not None:
            seen[chat["id"]] = {"chat_id": chat["id"], "type": chat.get("type"),
                                "text": msg.get("text", "")}
    print(json.dumps(list(seen.values()), ensure_ascii=False))
    if args.save and seen:
        chat_id = next(iter(seen))
        lines = []
        try:
            with open(ENV_PATH) as fh:
                lines = fh.read().splitlines()
        except FileNotFoundError:
            pass
        lines = [l for l in lines if not l.startswith("TELEGRAM_CHAT_ID=")]
        lines.append(f"TELEGRAM_CHAT_ID={chat_id}")
        with open(ENV_PATH, "w") as fh:
            fh.write("\n".join(lines) + "\n")
        print(f"saved TELEGRAM_CHAT_ID to {ENV_PATH}", file=sys.stderr)


def cmd_send_text(args):
    env = load_env()
    token, chat = need_token(env), need_chat(env, args.chat)
    payload = {"chat_id": chat, "text": args.text}
    if args.card:
        payload["reply_markup"] = buttons(args.card)
    res = api(token, "sendMessage", payload)
    print(json.dumps({"ok": res.get("ok"), "message_id": (res.get("result") or {}).get("message_id")}))


def cmd_send_package(args):
    env = load_env()
    token, chat = need_token(env), need_chat(env, args.chat)
    media = []
    for i, photo in enumerate(args.photo):
        item = {"type": "photo", "media": f"attach://photo{i}"}
        if i == 0 and args.caption:
            item["caption"] = args.caption[:1024]
        media.append(item)
    files = [(f"photo{i}", p) for i, p in enumerate(args.photo)]
    res = api(token, "sendMediaGroup",
              {"chat_id": chat, "media": json.dumps(media)}, files=files)
    ids = [m.get("message_id") for m in res.get("result", [])]
    sent = api(token, "sendMessage", {
        "chat_id": chat,
        "text": args.text or "¿Autorizo esta tarjeta?",
        "reply_markup": buttons(args.card),
        "reply_to_message_id": ids[-1] if ids else None,
    })
    print(json.dumps({"ok": res.get("ok") and sent.get("ok"), "message_ids": ids}))


def parse_callback(data):
    # tg:ap:14842 | tg:fx:14842 | tg:pz:14842
    m = re.match(r"^tg:(ap|fx|pz):(\d+)$", data or "")
    if not m:
        return None, None
    return {"ap": "approve", "fx": "fix", "pz": "pause"}[m.group(1)], int(m.group(2))


def cmd_poll(args):
    env = load_env()
    token = need_token(env)
    state = {"offset": 0}
    if os.path.exists(args.state):
        try:
            with open(args.state) as fh:
                state = json.load(fh)
        except (ValueError, OSError):
            state = {"offset": 0}
    res = api(token, "getUpdates",
              {"offset": state.get("offset", 0), "limit": 100, "timeout": 0})
    verdicts = []
    max_id = state.get("offset", 0)
    for upd in res.get("result", []):
        max_id = max(max_id, upd["update_id"] + 1)
        cb = upd.get("callback_query")
        if cb:
            action, card_id = parse_callback(cb.get("data"))
            try:
                api(token, "answerCallbackQuery", {"callback_query_id": cb["id"],
                                                   "text": "👍"})
            except Exception:
                pass
            verdicts.append({
                "update_id": upd["update_id"], "kind": "callback",
                "card_id": card_id, "action": action or "text",
                "text": cb.get("data") or "",
            })
            continue
        msg = upd.get("message") or {}
        text = msg.get("text", "")
        m = re.search(r"#(\d+)", text)
        verdicts.append({
            "update_id": upd["update_id"], "kind": "text",
            "card_id": int(m.group(1)) if m else None,
            "action": "text", "text": text,
        })
    state["offset"] = max_id
    parent = os.path.dirname(os.path.abspath(args.state))
    os.makedirs(parent, exist_ok=True)
    with open(args.state, "w") as fh:
        json.dump(state, fh)
    print(json.dumps(verdicts, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(prog="tg.py", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("chat-id")
    s.add_argument("--save", action="store_true")
    s.set_defaults(fn=cmd_chat_id)

    s = sub.add_parser("send-text")
    s.add_argument("text")
    s.add_argument("--card")
    s.add_argument("--chat")
    s.set_defaults(fn=cmd_send_text)

    s = sub.add_parser("send-package")
    s.add_argument("--card", required=True)
    s.add_argument("--photo", action="append", required=True)
    s.add_argument("--caption", default="")
    s.add_argument("--text")
    s.add_argument("--chat")
    s.set_defaults(fn=cmd_send_package)

    s = sub.add_parser("poll")
    s.add_argument("--state", required=True)
    s.set_defaults(fn=cmd_poll)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
