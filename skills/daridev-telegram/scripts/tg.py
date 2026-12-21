#!/usr/bin/env python3
"""Telegram gate helper for daridev --human sessions (forum-topics mode).

Stdlib only. Reads ~/.config/opencode/telegram-gate.env (TELEGRAM_BOT_TOKEN,
TELEGRAM_CHAT_ID for the private chat, TELEGRAM_GROUP_ID for the forum group).
Topic mapping lives in ~/.config/opencode/telegram-gate-topics.json.
Never reads the repo, never prints the token.

Subcommands:
  chat-id [--save]                      list chats that wrote to the bot; --save writes TELEGRAM_CHAT_ID
  group-id [--save]                     list supergroups seen; --save writes TELEGRAM_GROUP_ID
  topic-create --slug S --name N        create (or reuse) the forum topic for a project slug
  send-text TEXT [--card ID] [--thread SLUG|ID]
  send-package --card ID --photo P... [--thread SLUG|ID]
  poll --state PATH                     one getUpdates pass -> verdict JSON array on stdout
  dispatch [--idle-exit SECONDS]        long-poll daemon: routes verdicts by topic to queue files
  dispatch-start / dispatch-stop        manage the dispatch daemon (pidfile under /tmp/opencode/gate)
"""
import argparse
import json
import mimetypes
import os
import re
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid

ENV_PATH = os.path.expanduser("~/.config/opencode/telegram-gate.env")
TOPICS_PATH = os.environ.get(
    "TG_TOPICS_PATH", os.path.expanduser("~/.config/opencode/telegram-gate-topics.json"))
DISPATCH_STATE = os.path.expanduser("~/.config/opencode/telegram-gate-state.json")
QUEUE_DIR = os.environ.get("TG_QUEUE_DIR", "/tmp/opencode/gate")
DISPATCH_PID = os.path.join(QUEUE_DIR, "dispatch.pid")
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


def save_env_key(key, value):
    lines = []
    try:
        with open(ENV_PATH) as fh:
            lines = fh.read().splitlines()
    except FileNotFoundError:
        pass
    lines = [l for l in lines if not l.startswith(key + "=")]
    lines.append(f"{key}={value}")
    with open(ENV_PATH, "w") as fh:
        fh.write("\n".join(lines) + "\n")


def load_topics():
    try:
        with open(TOPICS_PATH) as fh:
            return json.load(fh)
    except (FileNotFoundError, ValueError):
        return {}


def save_topics(topics):
    with open(TOPICS_PATH, "w") as fh:
        json.dump(topics, fh, indent=2, ensure_ascii=False)


def load_registry():
    """message_id -> {card_id, card_name, slug} for inline packages awaiting a tap."""
    try:
        with open(os.path.join(QUEUE_DIR, "registry.json")) as fh:
            return json.load(fh)
    except (FileNotFoundError, ValueError):
        return {}


def register_message(message_id, card_id, card_name, slug):
    if not message_id:
        return
    os.makedirs(QUEUE_DIR, exist_ok=True)
    reg = load_registry()
    reg[str(message_id)] = {"card_id": int(card_id), "card_name": card_name or "",
                            "slug": slug or ""}
    with open(os.path.join(QUEUE_DIR, "registry.json"), "w") as fh:
        json.dump(reg, fh, ensure_ascii=False)


def api(token, method, payload=None, files=None, timeout=30):
    url = API.format(token=token, method=method)
    if files:
        boundary = "----tg" + uuid.uuid4().hex
        body = b""
        for name, value in (payload or {}).items():
            if value is None:
                continue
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
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as exc:
        if exc.code != 429:
            raise
        try:
            retry_after = int(json.load(exc).get("parameters", {}).get("retry_after", 5))
        except Exception:
            retry_after = 5
        time.sleep(min(max(retry_after, 1), 30))
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.load(resp)


ICON_EMOJI = {7322096: "🟦", 16766590: "🟨", 13338331: "🟪",
              9367192: "🟩", 16749490: "🟥", 16478047: "🟧"}


def short_name(name):
    return " ".join(str(name).split()[:6]).replace('"', "'")


def reply_keyboard(cards):
    """cards: list of (emoji, card_id, name). One row per action per card.

    Tapping a button sends its exact text as the user's own message, e.g.
    '✅ 🟩 #17416 \"[DEMO1] Footer and heading\"' — the tap IS the visible verdict.
    """
    rows = []
    for emoji, card_id, name in cards:
        s = short_name(name)
        for glyph in ("✅", "🔧", "⏸"):
            rows.append([{"text": f'{glyph} {emoji} #{card_id} "{s}"'}])
    return {"keyboard": rows, "resize_keyboard": True,
            "input_field_placeholder": "Veredicto o escribe tu texto…"}


def buttons(card_id, card_name=None):
    if card_name:
        s = short_name(card_name)
        labels = [f'✅ #{card_id} "{s}"', f'🔧 #{card_id} "{s}"', f'⏸ #{card_id} "{s}"']
    else:
        labels = ["✅ Autorizar", "🔧 Correcciones", "⏸ Pausar"]
    return {"inline_keyboard": [[
        {"text": labels[0], "callback_data": f"tg:ap:{card_id}"},
        {"text": labels[1], "callback_data": f"tg:fx:{card_id}"},
        {"text": labels[2], "callback_data": f"tg:pz:{card_id}"},
    ]]}


def topic_entry(thread_value):
    topics = load_topics()
    if str(thread_value).lstrip("-").isdigit():
        for entry in topics.values():
            if int(entry.get("thread_id", -1)) == int(thread_value):
                return entry
        return None
    return topics.get(thread_value)


def feedback_keyboard(action, card_id, card_name, use_disabled=True):
    """Post-tap keyboard (option B): one button per row (labels never truncate),
    the chosen one first with ✓ prefix + color style; all disabled."""
    glyph = {"approve": "✅", "fix": "🔧", "pause": "⏸"}
    prefix = {"approve": "ap", "fix": "fx", "pause": "pz"}
    style = {"approve": "success", "fix": "danger", "pause": "primary"}
    rows = []
    for act in ("approve", "fix", "pause"):
        label = f'{glyph[act]} #{card_id}'
        if card_name:
            label += f' "{short_name(card_name)}"'
        if act == action:
            label = "✓ " + label
        btn = {"text": label, "callback_data": f"tg:{prefix[act]}:{card_id}"}
        if act == action:
            btn["style"] = style[act]
        if use_disabled:
            btn["disabled"] = {}
        rows.append([btn])
    return {"inline_keyboard": rows}


def separator_line(entry, card_id, card_name):
    emoji = ICON_EMOJI.get(entry.get("icon_color"), "🟦") if entry else "🟦"
    name = (entry or {}).get("name", "GATE").upper()
    clean = str(card_name).replace('"', "'")
    return f'┈┈ {emoji} {name} · #{card_id} "{clean}" ┈┈'


def need_token(env):
    token = env.get("TELEGRAM_BOT_TOKEN", "")
    if not token:
        sys.exit(f"tg: no TELEGRAM_BOT_TOKEN in {ENV_PATH}")
    return token


def resolve_target(env, chat_override, thread_value):
    """Return (chat_id, thread_id|None, topic_entry|None). --thread slug resolves via mapping."""
    if thread_value:
        group = chat_override or env.get("TELEGRAM_GROUP_ID", "")
        if not group:
            sys.exit("tg: --thread needs TELEGRAM_GROUP_ID in env (run: tg.py group-id --save)")
        entry = topic_entry(thread_value)
        if str(thread_value).lstrip("-").isdigit():
            return group, int(thread_value), entry
        if not entry:
            sys.exit(f"tg: unknown topic slug '{thread_value}' (run: tg.py topic-create --slug {thread_value} --name ...)")
        return group, int(entry["thread_id"]), entry
    chat = chat_override or env.get("TELEGRAM_CHAT_ID", "")
    if not chat:
        sys.exit("tg: no TELEGRAM_CHAT_ID (run: tg.py chat-id --save after writing /start to the bot)")
    return chat, None, None


def iter_chats(updates):
    for upd in updates:
        msg = upd.get("message") or {}
        cb = upd.get("callback_query") or {}
        mcm = upd.get("my_chat_member") or {}
        for src in (msg, cb.get("message") or {}, mcm):
            chat = src.get("chat") or {}
            if chat.get("id") is not None:
                yield chat


def cmd_chat_id(args, group=False):
    env = load_env()
    token = need_token(env)
    res = api(token, "getUpdates", {"limit": 100})
    seen = {}
    for chat in iter_chats(res.get("result", [])):
        seen[chat["id"]] = {"chat_id": chat["id"], "type": chat.get("type"),
                            "title": chat.get("title"), "is_forum": chat.get("is_forum")}
    if group:
        seen = {k: v for k, v in seen.items() if v.get("type") in ("group", "supergroup")}
    print(json.dumps(list(seen.values()), ensure_ascii=False))
    if args.save and seen:
        chat_id = next(iter(seen))
        key = "TELEGRAM_GROUP_ID" if group else "TELEGRAM_CHAT_ID"
        save_env_key(key, chat_id)
        print(f"saved {key} to {ENV_PATH}", file=sys.stderr)


def cmd_group_id(args):
    cmd_chat_id(args, group=True)


def cmd_topic_create(args):
    env = load_env()
    token = need_token(env)
    group = args.chat or env.get("TELEGRAM_GROUP_ID", "")
    if not group:
        sys.exit("tg: no TELEGRAM_GROUP_ID in env (run: tg.py group-id --save)")
    topics = load_topics()
    if args.slug in topics:
        print(json.dumps({"slug": args.slug, **topics[args.slug], "reused": True}))
        return
    res = api(token, "createForumTopic",
              {"chat_id": group, "name": args.name, "icon_color": args.icon_color})
    topic = res.get("result") or {}
    entry = {"thread_id": topic.get("message_thread_id"), "name": args.name,
             "icon_color": args.icon_color}
    topics[args.slug] = entry
    save_topics(topics)
    print(json.dumps({"slug": args.slug, **entry, "reused": False}))


def maybe_separator(token, chat, thread, entry, card_id, card_name, enabled):
    if not (enabled and thread and card_id):
        return None
    if not card_name:
        sys.exit(f"tg: --thread with --card #{card_id} needs --card-name (never a bare id)")
    payload = {"chat_id": chat, "text": separator_line(entry, card_id, card_name),
               "message_thread_id": thread}
    res = api(token, "sendMessage", payload)
    return (res.get("result") or {}).get("message_id")


def cmd_send_text(args):
    env = load_env()
    token = need_token(env)
    chat, thread, entry = resolve_target(env, args.chat, args.thread)
    separated = maybe_separator(token, chat, thread, entry, args.card, args.card_name,
                                  not args.no_separator)
    payload = {"chat_id": chat, "text": args.text}
    if thread:
        payload["message_thread_id"] = thread
    if args.force_reply:
        payload["reply_markup"] = {"force_reply": True,
                                   "input_field_placeholder": args.placeholder or "Tu corrección…"}
    elif args.card:
        payload["reply_markup"] = buttons(args.card, args.card_name if separated or args.card_name else None)
    res = api(token, "sendMessage", payload)
    mid = (res.get("result") or {}).get("message_id")
    if args.force_reply and args.card and mid:
        fr_path = os.path.join(QUEUE_DIR, "forcereply.json")
        try:
            with open(fr_path) as fh:
                fr = json.load(fh)
        except (FileNotFoundError, ValueError):
            fr = {}
        fr[str(mid)] = {"card_id": int(args.card), "thread_id": thread}
        os.makedirs(QUEUE_DIR, exist_ok=True)
        with open(fr_path, "w") as fh:
            json.dump(fr, fh)
    elif args.card:
        register_message(mid, args.card, args.card_name or "", args.thread or "")
    print(json.dumps({"ok": res.get("ok"), "message_id": mid}))


def send_singles(token, chat, thread, photos, captions, first_caption, step_headers):
    """A1+ format: one sendPhoto per capture, step header when the caption's pN changes.

    On any failure mid-package, everything sent so far is deleted (rollback) so a
    retry never duplicates separators/headers/photos in the topic.
    """
    ids = []
    last_step = None
    try:
        for i, path in enumerate(photos):
            caption = ""
            if captions and i < len(captions):
                caption = captions[i][:1024]
            elif i == 0 and first_caption:
                caption = first_caption[:1024]
            m = re.match(r"^(p\d+)\b", caption)
            step = m.group(1) if m else None
            if step and step != last_step:
                title = step_headers.get(step, step)
                payload = {"chat_id": chat, "text": f"━━ {step} {title} ━━".replace("  ", " ")}
                if thread:
                    payload["message_thread_id"] = thread
                res = api(token, "sendMessage", payload)
                ids.append((res.get("result") or {}).get("message_id"))
                last_step = step
            payload = {"chat_id": chat}
            if thread:
                payload["message_thread_id"] = thread
            if caption:
                payload["caption"] = caption
            res = api(token, "sendPhoto", payload, files=[("photo", path)])
            ids.append((res.get("result") or {}).get("message_id"))
    except Exception:
        for mid in [i for i in ids if i]:
            try:
                api(token, "deleteMessage", {"chat_id": chat, "message_id": mid})
            except Exception:
                pass
        raise
    return [i for i in ids if i]


def cmd_send_package(args):
    env = load_env()
    token = need_token(env)
    chat, thread, entry = resolve_target(env, args.chat, args.thread)
    separated = maybe_separator(token, chat, thread, entry, args.card, args.card_name,
                                  not args.no_separator)
    if args.singles:
        step_headers = {}
        for spec in args.step_header or []:
            k, _, v = spec.partition("|")
            step_headers[k.strip()] = v.strip()
        try:
            ids = send_singles(token, chat, thread, args.photo,
                                args.photo_caption, args.caption, step_headers)
        except Exception:
            if separated:
                try:
                    api(token, "deleteMessage", {"chat_id": chat, "message_id": separated})
                except Exception:
                    pass
            raise
        follow_text = args.text or "¿Autorizo esta tarjeta?"
        if args.odoo_base and "Odoo:" not in follow_text:
            base = args.odoo_base.rstrip("/")
            follow_text += f"\nOdoo: {base}/web#id={args.card}&model=project.task&view_type=form"
        follow = {"chat_id": chat, "text": follow_text}
        if thread:
            follow["message_thread_id"] = thread
        if ids:
            follow["reply_to_message_id"] = ids[-1]
        if args.reply_keyboard:
            emoji = ICON_EMOJI.get((entry or {}).get("icon_color"), "🟦") if entry else "🟦"
            cards = [(emoji, args.card, args.card_name or "")]
            for spec in args.also_card or []:
                cid, cemoji, cname = spec.split("|", 2)
                cards.append((cemoji, cid, cname))
            follow["reply_markup"] = reply_keyboard(cards)
        else:
            follow["reply_markup"] = buttons(
                args.card, args.card_name if separated or args.card_name else None)
        sent = api(token, "sendMessage", follow)
        if not args.reply_keyboard:
            register_message((sent.get("result") or {}).get("message_id"),
                             args.card, args.card_name or "", args.thread or "")
        print(json.dumps({"ok": True, "message_ids": ids, "singles": True}))
        return
    media = []
    for i, photo in enumerate(args.photo):
        item = {"type": "photo", "media": f"attach://photo{i}"}
        if args.photo_caption and i < len(args.photo_caption):
            item["caption"] = args.photo_caption[i][:1024]
        elif i == 0 and args.caption:
            item["caption"] = args.caption[:1024]
        media.append(item)
    files = [(f"photo{i}", p) for i, p in enumerate(args.photo)]
    payload = {"chat_id": chat, "media": json.dumps(media)}
    if thread:
        payload["message_thread_id"] = thread
    res = api(token, "sendMediaGroup", payload, files=files)
    ids = [m.get("message_id") for m in res.get("result", [])]
    follow_text = args.text or "¿Autorizo esta tarjeta?"
    if args.odoo_base and "Odoo:" not in follow_text:
        base = args.odoo_base.rstrip("/")
        follow_text += f"\nOdoo: {base}/web#id={args.card}&model=project.task&view_type=form"
    follow = {"chat_id": chat, "text": follow_text}
    if thread:
        follow["message_thread_id"] = thread
    if ids:
        follow["reply_to_message_id"] = ids[-1]
    if args.reply_keyboard:
        emoji = ICON_EMOJI.get((entry or {}).get("icon_color"), "🟦") if entry else "🟦"
        cards = [(emoji, args.card, args.card_name or "")]
        for spec in args.also_card or []:
            cid, cemoji, cname = spec.split("|", 2)
            cards.append((cemoji, cid, cname))
        follow["reply_markup"] = reply_keyboard(cards)
    else:
        follow["reply_markup"] = buttons(args.card, args.card_name if separated or args.card_name else None)
    sent = api(token, "sendMessage", follow)
    if not args.reply_keyboard:
        register_message((sent.get("result") or {}).get("message_id"),
                         args.card, args.card_name or "", args.thread or "")
    print(json.dumps({"ok": res.get("ok") and sent.get("ok"), "message_ids": ids}))


def parse_callback(data):
    m = re.match(r"^tg:(ap|fx|pz):(\d+)$", data or "")
    if not m:
        return None, None
    return {"ap": "approve", "fx": "fix", "pz": "pause"}[m.group(1)], int(m.group(2))


BUTTON_TEXT_RE = re.compile(r"^(✅|🔧|⏸)\s+(?:\S+\s+)?#(\d+)\b")
BUTTON_ACTION = {"✅": "approve", "🔧": "fix", "⏸": "pause"}


def apply_feedback(token, chat_id, message_id, action, card_id, card_name):
    """Edit the message keyboard: chosen button disabled+✓, the rest disabled (option B)."""
    if not (message_id and action in ("approve", "fix", "pause")):
        return
    for use_disabled in (True, False):
        try:
            api(token, "editMessageReplyMarkup", {
                "chat_id": chat_id, "message_id": message_id,
                "reply_markup": feedback_keyboard(action, card_id, card_name, use_disabled)})
            return
        except Exception as exc:
            print(f"feedback edit failed (disabled={use_disabled}) msg={message_id}: {exc}",
                  file=sys.stderr, flush=True)


def verdicts_from_updates(token, updates, fr_registry=None, registry=None):
    verdicts = []
    for upd in updates:
        cb = upd.get("callback_query")
        if cb:
            action, card_id = parse_callback(cb.get("data"))
            msg = cb.get("message") or {}
            chat = msg.get("chat") or {}
            toast = {"approve": "✅ Autorizar registrado",
                     "fix": "🔧 Escribe tu corrección en este topic",
                     "pause": "⏸ Tarjeta pausada"}.get(action, "👍")
            try:
                api(token, "answerCallbackQuery", {"callback_query_id": cb["id"], "text": toast})
            except Exception:
                pass
            mid = msg.get("message_id")
            entry = (registry or {}).get(str(mid)) or {}
            name = entry.get("card_name") or ""
            if not name:
                nm = re.search(r'#\d+\s+"([^"]+)"', msg.get("text") or "")
                name = nm.group(1) if nm else ""
            apply_feedback(token, chat.get("id"), mid, action, card_id, name)
            verdicts.append({
                "update_id": upd["update_id"], "kind": "callback", "via": "callback",
                "card_id": card_id, "action": action or "text",
                "text": cb.get("data") or "", "message_id": mid,
                "chat_id": chat.get("id"), "thread_id": msg.get("message_thread_id"),
            })
            continue
        if "message" not in upd:
            continue
        msg = upd.get("message") or {}
        chat = msg.get("chat") or {}
        text = msg.get("text", "")
        if not text:
            continue  # service messages (topic created, joins) are not verdicts
        via, action, card_id = "text", "text", None
        bm = BUTTON_TEXT_RE.match(text)
        if bm:
            via = "keyboard"
            action = BUTTON_ACTION[bm.group(1)]
            card_id = int(bm.group(2))
        else:
            rt = msg.get("reply_to_message") or {}
            hit = (fr_registry or {}).get(str(rt.get("message_id")))
            if hit:
                via, action, card_id = "force_reply", "fix", hit["card_id"]
            else:
                m = re.search(r"#(\d+)", text)
                card_id = int(m.group(1)) if m else None
        verdicts.append({
            "update_id": upd["update_id"], "kind": "text", "via": via,
            "card_id": card_id, "action": action, "text": text,
            "chat_id": chat.get("id"), "thread_id": msg.get("message_thread_id"),
        })
    return verdicts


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
    verdicts = verdicts_from_updates(token, res.get("result", []), registry=load_registry())
    if res.get("result"):
        state["offset"] = max(state.get("offset", 0),
                              max(u["update_id"] for u in res["result"]) + 1)
    parent = os.path.dirname(os.path.abspath(args.state))
    os.makedirs(parent, exist_ok=True)
    with open(args.state, "w") as fh:
        json.dump(state, fh)
    print(json.dumps(verdicts, ensure_ascii=False))


def route_slug(verdict, topics_by_thread, env):
    thread_id = verdict.get("thread_id")
    if thread_id is not None and thread_id in topics_by_thread:
        return topics_by_thread[thread_id]
    if str(verdict.get("chat_id")) == str(env.get("TELEGRAM_GROUP_ID", "\0")):
        return "general"
    return "private"


def cmd_dispatch(args):
    env = load_env()
    token = need_token(env)
    state = {"offset": 0}
    if os.path.exists(DISPATCH_STATE):
        try:
            with open(DISPATCH_STATE) as fh:
                state = json.load(fh)
        except (ValueError, OSError):
            state = {"offset": 0}
    os.makedirs(QUEUE_DIR, exist_ok=True)
    fr_path = os.path.join(QUEUE_DIR, "forcereply.json")
    try:
        with open(fr_path) as fh:
            fr_registry = json.load(fh)
    except (FileNotFoundError, ValueError):
        fr_registry = {}
    last_activity = time.time()
    while True:
        topics = load_topics()
        by_thread = {int(v["thread_id"]): k for k, v in topics.items()
                     if v.get("thread_id") is not None}
        try:
            res = api(token, "getUpdates",
                      {"offset": state.get("offset", 0), "limit": 100, "timeout": 25,
                       "allowed_updates": ["message", "callback_query"]},
                      timeout=40)
        except Exception as exc:  # keep the daemon alive on transient errors
            print(f"dispatch: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
            time.sleep(5)
            continue
        updates = res.get("result", [])
        if not updates:
            if args.idle_exit and time.time() - last_activity > args.idle_exit:
                print("dispatch: idle exit", flush=True)
                return
            continue
        last_activity = time.time()
        reg_now = load_registry()
        for verdict in verdicts_from_updates(token, updates, fr_registry, reg_now):
            slug = route_slug(verdict, by_thread, env)
            path = os.path.join(QUEUE_DIR, slug, "queue.jsonl")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "a") as fh:
                fh.write(json.dumps(verdict, ensure_ascii=False) + "\n")
            print(f"routed -> {slug}: {verdict['action']} card={verdict['card_id']}", flush=True)
            if verdict.get("via") == "force_reply":
                fr_registry = {k: v for k, v in fr_registry.items()
                               if v.get("card_id") != verdict["card_id"]}
                with open(fr_path, "w") as fh:
                    json.dump(fr_registry, fh)
            elif verdict["action"] == "fix" and verdict.get("via") in ("keyboard", "callback"):
                pending = any(v.get("card_id") == verdict["card_id"]
                              for v in fr_registry.values())
                if not pending:
                    nm = re.search(r'"([^"]+)"', verdict["text"])
                    short = nm.group(1) if nm else (
                        reg_now.get(str(verdict.get("message_id")), {}) or {}).get("card_name", "")
                    prompt = {
                        "chat_id": verdict["chat_id"],
                        "text": f'🔧 Escribe las correcciones para #{verdict["card_id"]} "{short}" respondiendo a este mensaje.',
                        "reply_markup": {"force_reply": True,
                                         "input_field_placeholder": "Tu corrección…"},
                    }
                    if verdict.get("thread_id") is not None:
                        prompt["message_thread_id"] = verdict["thread_id"]
                    try:
                        sent = api(token, "sendMessage", prompt)
                        mid = (sent.get("result") or {}).get("message_id")
                        if mid:
                            fr_registry[str(mid)] = {"card_id": verdict["card_id"],
                                                     "thread_id": verdict.get("thread_id")}
                            with open(fr_path, "w") as fh:
                                json.dump(fr_registry, fh)
                    except Exception as exc:
                        print(f"dispatch: prompt failed: {exc}", file=sys.stderr, flush=True)
        state["offset"] = max(u["update_id"] for u in updates) + 1
        with open(DISPATCH_STATE, "w") as fh:
            json.dump(state, fh)


def cmd_keyboard_remove(args):
    env = load_env()
    token = need_token(env)
    chat, thread, _entry = resolve_target(env, args.chat, args.thread)
    payload = {"chat_id": chat,
               "text": args.text or "⌨️ Veredictos cerrados — teclado retirado.",
               "reply_markup": {"remove_keyboard": True}}
    if thread:
        payload["message_thread_id"] = thread
    res = api(token, "sendMessage", payload)
    print(json.dumps({"ok": res.get("ok")}))


def cmd_dispatch_start(args):
    os.makedirs(QUEUE_DIR, exist_ok=True)
    if os.path.exists(DISPATCH_PID):
        try:
            pid = int(open(DISPATCH_PID).read().strip())
            os.kill(pid, 0)
            print(json.dumps({"running": True, "pid": pid}))
            return
        except (ValueError, OSError):
            pass
    log = open(os.path.join(QUEUE_DIR, "dispatch.log"), "a")
    proc = subprocess.Popen(
        [sys.executable, os.path.abspath(__file__), "dispatch"],
        stdout=log, stderr=log, start_new_session=True, cwd=os.path.dirname(QUEUE_DIR))
    with open(DISPATCH_PID, "w") as fh:
        fh.write(str(proc.pid))
    print(json.dumps({"running": True, "pid": proc.pid}))


def cmd_dispatch_stop(args):
    if not os.path.exists(DISPATCH_PID):
        print(json.dumps({"running": False}))
        return
    try:
        pid = int(open(DISPATCH_PID).read().strip())
        os.kill(pid, signal.SIGTERM)
        os.remove(DISPATCH_PID)
        print(json.dumps({"running": False, "pid": pid}))
    except (ValueError, OSError):
        print(json.dumps({"running": False}))


def main():
    p = argparse.ArgumentParser(prog="tg.py", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("chat-id")
    s.add_argument("--save", action="store_true")
    s.set_defaults(fn=cmd_chat_id)

    s = sub.add_parser("group-id")
    s.add_argument("--save", action="store_true")
    s.set_defaults(fn=cmd_group_id)

    s = sub.add_parser("topic-create")
    s.add_argument("--slug", required=True)
    s.add_argument("--name", required=True)
    s.add_argument("--icon-color", type=int, default=7322096)
    s.add_argument("--chat")
    s.set_defaults(fn=cmd_topic_create)

    s = sub.add_parser("send-text")
    s.add_argument("text")
    s.add_argument("--card")
    s.add_argument("--card-name")
    s.add_argument("--chat")
    s.add_argument("--thread")
    s.add_argument("--no-separator", action="store_true")
    s.add_argument("--force-reply", action="store_true",
                   help="reply_markup ForceReply; with --card the prompt routes user answers to that card")
    s.add_argument("--placeholder", default="Tu corrección…")
    s.set_defaults(fn=cmd_send_text)

    s = sub.add_parser("send-package")
    s.add_argument("--card", required=True)
    s.add_argument("--card-name")
    s.add_argument("--photo", action="append", required=True)
    s.add_argument("--caption", default="")
    s.add_argument("--photo-caption", action="append",
                   help="per-photo caption in --photo order (repeatable; overrides --caption)")
    s.add_argument("--text")
    s.add_argument("--chat")
    s.add_argument("--thread")
    s.add_argument("--no-separator", action="store_true")
    s.add_argument("--reply-keyboard", action="store_true",
                   help="follow-up carries a reply keyboard (tap = user's own message)")
    s.add_argument("--singles", action="store_true",
                   help="one sendPhoto per capture with per-step headers (A1+ format)")
    s.add_argument("--step-header", action="append",
                   help='step header title "p1|Title" (repeatable)')
    s.add_argument("--odoo-base", help="instance base URL; appends the canonical card link")
    s.add_argument("--also-card", action="append",
                   help='extra keyboard card "id|emoji|name" (repeatable)')
    s.set_defaults(fn=cmd_send_package)

    s = sub.add_parser("keyboard-remove")
    s.add_argument("--text")
    s.add_argument("--chat")
    s.add_argument("--thread")
    s.set_defaults(fn=cmd_keyboard_remove)

    s = sub.add_parser("poll")
    s.add_argument("--state", required=True)
    s.set_defaults(fn=cmd_poll)

    s = sub.add_parser("dispatch")
    s.add_argument("--idle-exit", type=int, default=0)
    s.set_defaults(fn=cmd_dispatch)

    s = sub.add_parser("dispatch-start")
    s.set_defaults(fn=cmd_dispatch_start)

    s = sub.add_parser("dispatch-stop")
    s.set_defaults(fn=cmd_dispatch_stop)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
