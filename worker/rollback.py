#!/usr/bin/env python3
"""Rollback Worker webhook -> VM polling supervisor."""
import pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path.home() /
    "workspace/custom-connectors/custom.telegram-bot/bin"))
from telegram_api import call

ROOT = pathlib.Path.home() / "workspace/telegram-bot"
(ROOT / "worker-primary").unlink(missing_ok=True)
r = call("deleteWebhook", {"drop_pending_updates": False})
print("deleteWebhook", r.get("ok"), r.get("description", ""))
time.sleep(2)
out = open(ROOT / "logs/supervisor.out", "ab")
subprocess.Popen([sys.executable, str(ROOT / "supervisor.py")],
                 stdout=out, stderr=out, start_new_session=True)
time.sleep(5)
print("supervisor pid", (ROOT / "supervisor.pid").read_text().strip())
print("heartbeat", (ROOT / "heartbeat.json").read_text())
