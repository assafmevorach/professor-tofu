#!/usr/bin/env python3
"""Deploy example-chat-worker Worker + DO + custom domain.
Webhook secret generated locally, stored 600, never printed.
GEMINI_API_KEY is NOT set here: the owner adds it in the dashboard so the
raw key never passes through chat or this VM. Redeploy preserves it
(bindings not listed are kept only if keep_bindings includes secrets).
"""
import json, os, secrets, sys, urllib.request, urllib.error, uuid, pathlib
sys.path.insert(0, os.path.expanduser("~/workspace/codex-channel"))
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from cf_tunnel_setup import call
from dynamic_credentials import add_surrogate_to_request, read_json_response

ACCT = os.environ["CF_ACCOUNT_ID"]
ZONE = os.environ["CF_ZONE_ID"]
HOST = "bot.example.invalid"
NAME = "example-chat-worker"
ROOT = pathlib.Path.home() / "workspace/telegram-bot"
SECRET_FILE = ROOT / "worker/webhook-secret.json"

if SECRET_FILE.exists():
    wh = json.loads(SECRET_FILE.read_text())["secret"]
    print("webhook secret exists")
else:
    wh = secrets.token_urlsafe(32)
    fd = os.open(SECRET_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump({"secret": wh}, f)
    os.chmod(SECRET_FILE, 0o600)
    print("webhook secret generated, stored 600")

allow = json.loads((ROOT / "allowlist.json").read_text())
# NB: GET on the script itself returns JS code, not JSON; settings is JSON.
s, j = call("GET", f"/accounts/{ACCT}/workers/scripts/{NAME}/settings")
exists = bool(j.get("success"))
print("script exists:", exists)

metadata = {
    "main_module": "worker.js",
    "compatibility_date": "2026-12-31",
    "keep_bindings": ["secret_text"],
    # Workers Logs on the free allowance (0.5 GB/day ingestion, stops
    # ingesting at the limit, no overage billing). Structured bot_reply
    # logs carry outcome/shape only, never message text or ids.
    "observability": {
        "enabled": True,
        "head_sampling_rate": 1,
        "logs": {"enabled": True, "invocation_logs": True,
                 "head_sampling_rate": 1},
        "traces": {"enabled": False},
    },
    "bindings": [
        {"type": "durable_object_namespace", "name": "BOT", "class_name": "BotState"},
        {"type": "ai", "name": "AI"},
        {"type": "secret_text", "name": "WEBHOOK_SECRET", "text": wh},
        {"type": "secret_text", "name": "ALLOW_PRIVATE",
         "text": ",".join(map(str, allow["private_chat_ids"]))},
        {"type": "secret_text", "name": "ALLOW_GROUP",
         "text": ",".join(map(str, allow["group_chat_ids"]))},
    ],
}
if not exists:
    metadata["migrations"] = {"new_tag": "v1", "new_sqlite_classes": ["BotState"]}

import hashlib
harness = "\n\n".join((ROOT / 'templates' / name.replace('.md', '.example.md')).read_text() for name in
                       ["IDENTITY.md", "SOUL.md", "MEMORY.md", "AGENTS.md"])
harness_hash = hashlib.sha256(harness.encode()).hexdigest()[:12]
code = (ROOT / "worker/worker.js").read_text()
assert "__HARNESS_MD__" in code, "harness placeholder missing"
code = code.replace('"__HARNESS_MD__"', json.dumps(harness))
code = code.replace('"__HARNESS_HASH__"', json.dumps(harness_hash))
code = code.encode()
print("harness embedded", harness_hash, len(harness), "chars")
boundary = "----tg" + uuid.uuid4().hex
def part(name, filename, ctype, data):
    h = f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"'
    if filename:
        h += f'; filename="{filename}"'
    h += f"\r\nContent-Type: {ctype}\r\n\r\n"
    return h.encode() + data + b"\r\n"
body = (part("metadata", None, "application/json", json.dumps(metadata).encode())
        + part("worker.js", "worker.js", "application/javascript+module", code)
        + f"--{boundary}--\r\n".encode())
req = urllib.request.Request(
    f"https://api.cloudflare.com/client/v4/accounts/{ACCT}/workers/scripts/{NAME}",
    data=body, method="PUT",
    headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
add_surrogate_to_request(req, "custom.cloudflare-tunnel",
                         allowed_hosts=["api.cloudflare.com"])
try:
    with urllib.request.urlopen(req, timeout=60) as r:
        s, j = r.status, read_json_response(r)
except urllib.error.HTTPError as e:
    s, j = e.code, read_json_response(e)
if not j.get("success"):
    print("worker deploy FAILED", s, j.get("errors")); sys.exit(1)
print("worker deploy OK", s)

s, j = call("GET", f"/accounts/{ACCT}/workers/domains")
doms = [d for d in (j.get("result") or []) if d["hostname"] == HOST]
if doms:
    print("custom domain exists")
else:
    s, j = call("PUT", f"/accounts/{ACCT}/workers/domains",
                {"hostname": HOST, "service": NAME, "zone_id": ZONE,
                 "environment": "production"})
    if not j.get("success"):
        print("custom domain FAILED", s, j.get("errors")); sys.exit(1)
    print("custom domain OK")
print("DONE https://" + HOST)
