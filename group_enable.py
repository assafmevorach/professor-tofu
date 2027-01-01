"""Group auto-enable: only the owner's own group mention allowlists a group.

A stranger mentioning the bot in some other group can never claim it.
Once allowlisted, everybody in that group gets mention-only replies.
"""
import json, os, pathlib, tempfile

OWNER_USER_ID = <owner-id>  # the owner; equals his private chat id


def maybe_auto_allowlist(chat, sender, mention, allowlist_path):
    """Return True if this update newly allowlisted the group."""
    if not mention:
        return False
    if (chat or {}).get("type") not in ("group", "supergroup"):
        return False
    if (sender or {}).get("id") != OWNER_USER_ID or sender.get("is_bot"):
        return False
    cid = chat.get("id")
    if cid is None:
        return False
    path = pathlib.Path(allowlist_path)
    try:
        data = json.loads(path.read_text())
    except Exception:
        data = {"group_chat_ids": [], "private_chat_ids": [OWNER_USER_ID]}
    groups = data.setdefault("group_chat_ids", [])
    if cid in groups:
        return False
    groups.append(cid)
    # Atomic replace so a crash mid-write cannot corrupt the allowlist.
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(json.dumps(data))
        os.chmod(tmp, 0o600)
        os.replace(tmp, path)
    except Exception:
        try:
            os.unlink(tmp)
        except Exception:
            pass
        raise
    return True
