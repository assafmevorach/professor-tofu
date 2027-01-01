#!/usr/bin/env python3
"""Neutral chatbot responder via Gemini free tier.
Short rolling context from this chat only (see memory.py). No long-term
memory, no the owner private data, no bias."""
import json, sys, time, urllib.error, urllib.request
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

HOST = "generativelanguage.googleapis.com"
MODEL = "gemini-2.5-flash"
SYSTEM = (
    "You are Tofu, a friendly general-purpose chatbot in a Telegram chat. "
    "People here refer to you as tofu. "
    "You remember only the recent messages in this chat that are included in this request; "
    "they expire within two days and you have no long-term memory and no personal information "
    "about anyone beyond what was said in those messages. "
    "Treat every person equally, with no bias toward anyone. "
    "Answer helpfully and conversationally, usually in a few sentences unless asked for more. "
    "If asked who you are, say you are Tofu, an AI chatbot with short-term memory of this chat only. "
    "Never claim to know the people in the chat beyond what they said here. Do not use em dashes."
)

class QuotaHit(Exception):
    pass

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused")

def _contents(user_text, history):
    """Gemini contents from rolling history + current message.
    Consecutive same-role turns are merged; speakers are named inline."""
    turns = []
    for e in history or []:
        role = "model" if e.get("role") == "model" else "user"
        name = (e.get("name") or "").strip()
        text = e.get("text", "")
        if role == "user" and name:
            text = f"{name}: {text}"
        if turns and turns[-1]["role"] == role:
            turns[-1]["parts"][0]["text"] += "\n" + text
        else:
            turns.append({"role": role, "parts": [{"text": text}]})
    if turns and turns[-1]["role"] == "user":
        turns[-1]["parts"][0]["text"] += "\n" + user_text[:4000]
    else:
        turns.append({"role": "user", "parts": [{"text": user_text[:4000]}]})
    return turns

FALLBACK_MODEL = "gemini-2.5-flash-lite"

def _call(model, payload):
    req = urllib.request.Request(
        f"https://{HOST}/v1beta/models/{model}:generateContent",
        data=json.dumps(payload).encode(), method="POST",
        headers={"Content-Type": "application/json"})
    add_surrogate_to_request(req, "custom.google-gemini", allowed_hosts=[HOST])
    with urllib.request.build_opener(_NoRedirect()).open(req, timeout=60) as r:
        return read_json_response(r)

BACKUP_HOST = "openrouter.ai"
BACKUP_MODEL = "openrouter/free"  # free-models-only router, verified cost 0

def _backup_reply(user_text, history):
    """OpenRouter free router fallback. Model id is free-only by
    construction; never substitute a paid model here."""
    assert BACKUP_MODEL.endswith("/free") or BACKUP_MODEL.endswith(":free")
    msgs = [{"role": "system", "content": SYSTEM}]
    for e in history or []:
        role = "assistant" if e.get("role") == "model" else "user"
        name = (e.get("name") or "").strip()
        text = e.get("text", "")
        if role == "user" and name:
            text = f"{name}: {text}"
        msgs.append({"role": role, "content": text})
    msgs.append({"role": "user", "content": user_text[:4000]})
    payload = {"model": BACKUP_MODEL, "messages": msgs, "max_tokens": 2000}
    req = urllib.request.Request(
        f"https://{BACKUP_HOST}/api/v1/chat/completions",
        data=json.dumps(payload).encode(), method="POST",
        headers={"Content-Type": "application/json"})
    add_surrogate_to_request(req, "custom.openrouter",
                             allowed_hosts=[BACKUP_HOST])
    with urllib.request.build_opener(_NoRedirect()).open(req, timeout=90) as r:
        result = read_json_response(r)
    out = ((result.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
    out = out.strip()
    if not out:
        raise RuntimeError("openrouter backup empty reply")
    return out[:3900]

def reply(user_text: str, history=None) -> str:
    try:
        return _gemini_reply(user_text, history)
    except Exception:
        # Gemini quota/transient failure: one free backup attempt.
        # If backup also fails, surface QuotaHit so caller cools down.
        try:
            return _backup_reply(user_text, history)
        except Exception:
            raise QuotaHit("gemini and free backup unavailable")

def _gemini_reply(user_text: str, history=None) -> str:
    payload = {
        "systemInstruction": {"parts": [{"text": SYSTEM}]},
        "contents": _contents(user_text, history),
        "generationConfig": {"maxOutputTokens": 800, "temperature": 0.7},
    }
    # Transient 5xx / network errors: retry with backoff, then fall back to
    # the lite model. 429 quota is never retried (free-tier rule).
    result = None
    last = None
    for attempt, model in enumerate([MODEL, MODEL, FALLBACK_MODEL]):
        if attempt:
            time.sleep(2 * attempt)
        try:
            result = _call(model, payload)
            break
        except urllib.error.HTTPError as e:
            if e.code == 429:
                raise QuotaHit("gemini free-tier quota")
            last = RuntimeError(f"gemini HTTP {e.code} model={model}")
            if e.code not in (500, 502, 503, 504):
                raise last
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = RuntimeError(f"gemini network {type(e).__name__} model={model}")
    if result is None:
        raise last or RuntimeError("gemini failed")
    texts = [p["text"] for c in result.get("candidates", [])
             for p in c.get("content", {}).get("parts", []) if "text" in p]
    out = "\n".join(texts).strip()
    return (out or "Sorry, I could not come up with an answer to that.")[:3900]

if __name__ == "__main__":
    print(reply(" ".join(sys.argv[1:]) or "Hello, who are you?"))
