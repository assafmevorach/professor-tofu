"""Validate companion scripts as source only. No live connector imports or calls."""
import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from adapters import render

manifest = json.loads((ROOT / "manifest.json").read_text())
for name in ["monitor.py", "revive.py"]:
    original = (ROOT.parent / name).read_text()
    out = render(name, original)
    ast.parse(out)
    if name == "monitor.py":
        assert manifest["harness"] in out and "TOFU_PROFILE" in out
        assert "GEMINI_API_KEY" not in out
    else:
        assert "webhook-secret.json" not in out and "TOFU_ADMIN_SECRET" in out
        assert "X-Tofu-Admin" in out and "subprocess.run" not in out
        assert 'if not last_ts' in out
    try:
        render(name, out)
    except ValueError:
        pass
    else:
        raise AssertionError("refuse reapplying a patch to changed input")
    print(name, "source and compilation checks passed")
