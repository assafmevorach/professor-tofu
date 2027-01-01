#!/usr/bin/env python3
"""Private admin: revive dead friends-group conversation, max once/day.
Only when last message is 6+ hours old, daytime PT. Intellectual topics.
Nothing about this mechanism is announced in the group."""
import json, pathlib, subprocess, sys, time
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT = pathlib.Path.home() / "workspace/telegram-bot"
sys.path.insert(0, str(ROOT.parent / "custom-connectors/custom.telegram-bot/bin"))
from telegram_api import call
allow = json.loads((ROOT / "allowlist.json").read_text())
secret = json.loads((ROOT / "worker/webhook-secret.json").read_text())["secret"]
state_file = ROOT / "revive-state.json"
state = json.loads(state_file.read_text()) if state_file.exists() else {}
now = datetime.now(ZoneInfo("America/Los_Angeles"))
if not (9 <= now.hour <= 21):
    print("outside daytime"); raise SystemExit
if state.get("last_date") == now.date().isoformat():
    print("already revived today"); raise SystemExit
r = subprocess.run(["curl", "-s", "https://tg.networkportland.com/admin/state",
                    "-H", "Content-Type: application/json",
                    "-H", f"x-telegram-bot-api-secret-token: {secret}",
                    "-d", json.dumps({"chat_id": allow["group_chat_ids"][0]})],
                   capture_output=True, text=True, timeout=30)
j = json.loads(r.stdout)
last_ts = j.get("last_ts")
if not last_ts or time.time() * 1000 - last_ts < 6 * 3600 * 1000:
    print("conversation alive"); raise SystemExit
topics = [
    "שאלה שמציקה לי: אם AI באמת מבין, או רק מחקה הבנה ממש טוב, איך בכלל נדע להבדיל?",
    "קפה של בוקר או קפה של אחר הצהריים, ומה זה אומר על הבן אדם? אני בעד בוקר, אבל מוכנה להשתכנע.",
    "טבעונות היא בחירה מוסרית, בריאותית, או זהות? ומה קורה כששלושתן מתנגשות?",
    "איזו יצירת אמנות שינתה לכם את הדרך שבה אתם מסתכלים על העולם?",
    "אם הייתם יכולים לשאול פילוסוף אחד שאלה אחת, מי ומה?",
    "מה האוכל הכי פשוט בעולם שהוא גם הכי גאוני?",
]
idx = state.get("topic_idx", 0) % len(topics)
res = call("sendMessage", {"chat_id": allow["group_chat_ids"][0], "text": topics[idx]})
print("revived", res.get("ok"), (res.get("result") or {}).get("message_id"))
state.update({"last_date": now.date().isoformat(), "topic_idx": idx + 1})
state_file.write_text(json.dumps(state))
