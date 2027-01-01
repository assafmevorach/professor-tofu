#!/usr/bin/env python3
"""Short rolling per-chat context for the Telegram bot.

Stores only recent messages from allowlisted chats: last MAX_MESSAGES per
chat, each truncated, expiring after EXPIRY_SECONDS. File mode 600.
No long-term memory, no data from any other source.
"""
import json, os, pathlib, time

ROOT = pathlib.Path.home() / "workspace/telegram-bot"
CONTEXT_FILE = ROOT / "context.json"
MAX_MESSAGES = 50
MAX_CHARS = 800
EXPIRY_SECONDS = 48 * 3600


def _load(path=CONTEXT_FILE):
    try:
        data = json.loads(pathlib.Path(path).read_text())
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save(data, path=CONTEXT_FILE):
    path = pathlib.Path(path)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False))
    os.chmod(tmp, 0o600)
    tmp.replace(path)
    os.chmod(path, 0o600)


def _prune(entries, now):
    entries = [e for e in entries if now - e.get("ts", 0) < EXPIRY_SECONDS]
    return entries[-MAX_MESSAGES:]


def add(chat_id, role, name, text, now=None, path=CONTEXT_FILE):
    """Append one message (role: 'user' or 'model') to a chat's context."""
    text = (text or "").strip()[:MAX_CHARS]
    if not text or chat_id is None:
        return
    now = time.time() if now is None else now
    data = _load(path)
    key = str(chat_id)
    entries = _prune(data.get(key, []), now)
    entries.append({"role": role, "name": (name or "")[:40],
                    "text": text, "ts": now})
    data[key] = entries[-MAX_MESSAGES:]
    # Drop chats whose context has fully expired.
    data = {k: v for k, v in data.items() if _prune(v, now)}
    _save(data, path)


def history(chat_id, now=None, path=CONTEXT_FILE):
    """Return unexpired recent entries for a chat, oldest first."""
    now = time.time() if now is None else now
    return _prune(_load(path).get(str(chat_id), []), now)
