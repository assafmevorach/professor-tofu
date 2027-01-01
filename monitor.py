#!/usr/bin/env python3
"""Lightweight $0 monitor for the Tofu Telegram bot (Worker webhook).

Checks, without reading any group message text:
  1. Worker /health: ok, brain connected, search + warm persona live.
  2. Telegram getWebhookInfo: webhook URL correct, pending updates low,
     no recent webhook delivery error. (Skip with --health-only, which
     needs no credential and is what env-doctor runs every 20 minutes.)

Writes logs/monitor-state.json + one line to logs/monitor.log.
Exit 0 healthy, 1 unhealthy (env-doctor turns that into a FAIL alert).
Reply-level visibility lives in Cloudflare Workers Logs: structured
bot_reply events (outcome, grounded, sources, latency), no text/ids.
"""
import json, pathlib, sys, time, urllib.request

ROOT = pathlib.Path.home() / "workspace/telegram-bot"
STATE = ROOT / "logs/monitor-state.json"
LOG = ROOT / "logs/monitor.log"
HEALTH = "https://tg.networkportland.com/health"
WEBHOOK = "https://tg.networkportland.com/webhook"


def check_health():
    req = urllib.request.Request(HEALTH, headers={
        "User-Agent": "TelegramBot (like TwitterBot)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        h = json.loads(r.read())
    problems = []
    if not h.get("ok"):
        problems.append("health ok=false")
    if not h.get("brain"):
        problems.append("brain not connected (GEMINI_API_KEY secret missing)")
    if not h.get("search"):
        problems.append("search feature flag missing (old Worker version?)")
    if h.get("persona") != "active-v4-soul-memory":
        problems.append(f"persona flag {h.get('persona')!r}, expected active-v4-soul-memory")
    return h, problems


def check_webhook():
    sys.path.insert(0, str(pathlib.Path.home() /
        "workspace/custom-connectors/custom.telegram-bot/bin"))
    from telegram_api import call
    info = call("getWebhookInfo").get("result", {})
    problems = []
    if info.get("url") != WEBHOOK:
        problems.append(f"webhook url {info.get('url')!r}")
    pending = info.get("pending_update_count", 0)
    if pending > 5:
        problems.append(f"pending_update_count {pending}")
    err_date = info.get("last_error_date")
    if err_date and time.time() - err_date < 900:
        problems.append("recent webhook error: " +
                        str(info.get("last_error_message", ""))[:120])
    summary = {"url": info.get("url"), "pending": pending,
               "last_error_date": err_date,
               "last_error_message": info.get("last_error_message")}
    return summary, problems


def main():
    health_only = "--health-only" in sys.argv
    problems, detail = [], {}
    try:
        detail["health"], p = check_health()
        problems += p
    except Exception as e:
        problems.append(f"health check failed: {type(e).__name__} {e}")
    if not health_only:
        try:
            detail["webhook"], p = check_webhook()
            problems += p
        except Exception as e:
            problems.append(f"webhook check failed: {type(e).__name__} {e}")
    state = {"ts": int(time.time()), "healthy": not problems,
             "problems": problems, "detail": detail,
             "health_only": health_only}
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2))
    line = (f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} "
            f"{'OK' if not problems else 'ALERT'} "
            f"health={detail.get('health')} "
            f"webhook={detail.get('webhook')} problems={problems}\n")
    with open(LOG, "a") as f:
        f.write(line)
    print(line.strip())
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
