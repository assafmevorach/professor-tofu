#!/usr/bin/env python3
"""Watchdog for the Telegram bot supervisor.

Checks every 30s: supervisor process alive and heartbeat fresh (<90s).
Dead or stale: restart supervisor (its flock prevents duplicates) and
log an ALERT line. Single instance via flock. Started by supervisor.py
and by env-doctor; each revives the other after a VM restart once
env-doctor next runs.
"""
import fcntl, json, os, pathlib, subprocess, sys, time

ROOT = pathlib.Path.home() / "workspace/telegram-bot"
HEART = ROOT / "heartbeat.json"
LOG = ROOT / "logs/watchdog.log"

_lock_fd = os.open(ROOT / "watchdog.lock", os.O_CREAT | os.O_RDWR, 0o600)
try:
    fcntl.flock(_lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError:
    sys.exit(0)
(ROOT / "watchdog.pid").write_text(str(os.getpid()))


def log(obj):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a") as f:
        f.write(json.dumps(obj) + "\n")


def supervisor_pid():
    try:
        pid = int((ROOT / "supervisor.pid").read_text().strip())
        os.kill(pid, 0)
        return pid
    except Exception:
        return None


def heartbeat_age():
    try:
        return time.time() - json.loads(HEART.read_text())["ts"]
    except Exception:
        return 999999


def restart(reason):
    log({"event": "ALERT_restart_supervisor", "reason": reason,
         "ts": int(time.time())})
    out = open(ROOT / "logs/supervisor.out", "ab")
    subprocess.Popen([sys.executable, str(ROOT / "supervisor.py")],
                     stdout=out, stderr=out, start_new_session=True)


log({"event": "watchdog_start", "pid": os.getpid(), "ts": int(time.time())})
stale_since = None
while True:
    pid, age = supervisor_pid(), heartbeat_age()
    if pid is None:
        restart("supervisor_dead")
        time.sleep(60)
    elif age > 90:
        # Alive but heartbeat stale: give it one cycle, then restart.
        # Heartbeat is threaded, so stale means genuinely wedged.
        if stale_since is None:
            stale_since = time.time()
        elif time.time() - stale_since > 60:
            log({"event": "ALERT_supervisor_wedged", "pid": pid,
                 "heartbeat_age": int(age), "ts": int(time.time())})
            try:
                os.kill(pid, 15)
            except Exception:
                pass
            time.sleep(5)
            restart("supervisor_wedged")
            stale_since = None
            time.sleep(60)
    else:
        stale_since = None
    time.sleep(30)
