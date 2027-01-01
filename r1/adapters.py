"""Pure local adapter builder. No imports from live scripts, no writes or networking."""
import sys, json
from pathlib import Path

HEALTH = '''    import os
    expected = os.environ.get("TOFU_PROFILE", "full")
    release = os.environ.get("TOFU_RELEASE", "r1")
    if release not in ("r1","r2") or expected not in ("limited", "full") or h.get("profile") != expected or h.get("release") != release:
        problems.append("unexpected Worker version or profile")
    if not h.get("brain"):
        problems.append("brain binding unavailable")
    if h.get("release") in ("r1","r2"):
        if h.get("harness_hash") != "EXPECTED_HASH" or h.get("build") != "EXPECTED_BUILD":
            problems.append("unexpected harness or build")
    elif not h.get("search"):
        problems.append("unexpected legacy health response")
'''

ACTIVITY = '''import os, urllib.request
class RefuseRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect blocked")

secret = os.environ["TOFU_ADMIN_SECRET"]
if len(secret.strip()) < 32 or len(allow["group_chat_ids"]) != 1:
    raise SystemExit("invalid private configuration")
req = urllib.request.Request(ADMIN_URL, data=json.dumps({"chat_id":allow["group_chat_ids"][0]}).encode(), headers={"X-Tofu-Admin": secret})
with urllib.request.build_opener(RefuseRedirect()).open(req, timeout=10) as r:
    j = json.load(r)
if set(j) != {"last_ts"}:
    raise SystemExit("unexpected activity response")
'''

def render(name, source):
    if "TOFU_PROFILE" in source or "TOFU_ADMIN_SECRET" in source:
        raise ValueError("already adapted")
    if name == "monitor.py":
        start, end = '    if not h.get("brain"):', '    if h.get("persona")'
        manifest = json.loads(Path(__file__).with_name('manifest.json').read_text())
        replacement = HEALTH.replace('EXPECTED_HASH', manifest['harness']).replace('EXPECTED_BUILD', manifest['build'])
    elif name == "revive.py":
        import re
        start, end = 'r = subprocess.run(', 'last_ts = j.get("last_ts")'
        urls = re.findall(r'"(https://[a-zA-Z0-9.-]+/admin/state)"', source)
        if len(urls) != 1:
            raise ValueError("unexpected admin URL")
        existing = [line for line in source.splitlines() if line.startswith("secret = json.loads(")]
        if len(existing) != 1:
            raise ValueError("unexpected secret reader")
        source = source.replace(existing[0], "")
        replacement = ACTIVITY.replace("ADMIN_URL", repr(urls[0]))
    else:
        raise ValueError("unsupported source")
    if source.count(start) != 1 or source.count(end) != 1 or source.index(end) <= source.index(start):
        raise ValueError("source changed")
    result = source[:source.index(start)] + replacement + source[source.index(end):]
    compile(result, name, "exec")
    return result

if __name__ == "__main__":
    path = Path(sys.argv[1])
    print(render(path.name, path.read_text()), end="")
