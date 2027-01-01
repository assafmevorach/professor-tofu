#!/usr/bin/env python3
"""Cut over Telegram bot VM polling -> Cloudflare Worker webhook.
Refuses unless Worker health shows brain connected (GEMINI_API_KEY set).
Rollback: rollback.py (deleteWebhook + restart VM supervisor)."""
import json, os, pathlib, signal, sys, time, urllib.request
sys.path.insert(0, str(pathlib.Path.home() /
    "workspace/custom-connectors/custom.telegram-bot/bin"))
from telegram_api import call

ROOT = pathlib.Path.home() / "workspace/telegram-bot"
_req = urllib.request.Request("https://tg.networkportland.com/health",
    headers={"User-Agent": "TelegramBot (like TwitterBot)"})
health = json.loads(urllib.request.urlopen(_req, timeout=30).read())
print("health", health)
if not health.get("brain"):
    print("REFUSED: GEMINI_API_KEY secret not set on Worker yet")
    sys.exit(2)
wh = json.loads((ROOT / "worker/webhook-secret.json").read_text())["secret"]
for name in ("watchdog.pid", "supervisor.pid"):
    try:
        pid = int((ROOT / name).read_text().strip())
        os.kill(pid, signal.SIGTERM)
        print("stopped", name, pid)
    except Exception as e:
        print(name, "not running", type(e).__name__)
time.sleep(3)
r = call("setWebhook", {
    "url": "https://tg.networkportland.com/webhook",
    "secret_token": wh,
    "allowed_updates": ["message", "my_chat_member"],
    "drop_pending_updates": False})
print("setWebhook", r.get("ok"), r.get("description", ""))
info = call("getWebhookInfo")
res = info.get("result", {})
print("webhook url", res.get("url"), "pending", res.get("pending_update_count"),
      "last_error", res.get("last_error_message"))
if res.get("url"):
    (ROOT / "worker-primary").write_text(
        "Worker webhook primary. Rollback removes this marker.\n")
    print("worker-primary marker set; env-doctor will not revive VM polling")
