#!/usr/bin/env python3
"""Telegram chatbot: neutral LLM replies, short rolling per-chat memory.
Private: allowlisted chats only. Group: allowlisted + mention or reply-to-bot.
No message text logged. Rate limits in memory. Gemini free tier, 429 = cooldown."""
import collections, fcntl, json, os, random, re, subprocess, sys, threading, time, pathlib
sys.path.insert(0, str(pathlib.Path.home()/"workspace/custom-connectors/custom.telegram-bot/bin"))
sys.path.insert(0, str(pathlib.Path.home()/"workspace/telegram-bot"))
from telegram_api import call
import llm, memory
from group_enable import maybe_auto_allowlist
ROOT=pathlib.Path.home()/"workspace/telegram-bot"
STATE=ROOT/"state.json"; LOG=ROOT/"logs/updates.log"; HEART=ROOT/"heartbeat.json"
BOT_USERNAME="ProfessorAI1023_bot"
# Single-instance lock, permanent fix Dec 31, 2026 10:34 PM PT: duplicate
# supervisors (env-doctor restart while a slow Gemini reply stalled the
# heartbeat, plus relative-path launches its pgrep missed) fought over
# getUpdates with Telegram 409 Conflict and ate each other's updates.
# A second instance now exits immediately, whoever launches it.
_lock_fd=os.open(ROOT/"supervisor.lock",os.O_CREAT|os.O_RDWR,0o600)
try:
    fcntl.flock(_lock_fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
except OSError:
    print(json.dumps({"event":"duplicate_exit","pid":os.getpid()}),flush=True)
    sys.exit(0)
(ROOT/"supervisor.pid").write_text(str(os.getpid()))
_offset=[0]
def _heartbeat():
    while True:
        try: HEART.write_text(json.dumps({"ts":time.time(),"offset":_offset[0],"mode":"llm-chatbot","pid":os.getpid()}))
        except Exception: pass
        time.sleep(20)
threading.Thread(target=_heartbeat,daemon=True).start()
# Mutual revival: supervisor starts watchdog, watchdog restarts
# supervisor. Watchdog flock makes duplicate starts harmless.
try:
    _wout=open(ROOT/"logs/watchdog.out","ab")
    subprocess.Popen([sys.executable,str(ROOT/"watchdog.py")],
                     stdout=_wout,stderr=_wout,start_new_session=True)
except Exception:
    pass
def allowlists():
    try:
        d=json.loads((ROOT/"allowlist.json").read_text())
        return set(d.get("private_chat_ids",[])), set(d.get("group_chat_ids",[]))
    except Exception:
        return set(), set()
def load():
    try: return json.loads(STATE.read_text())
    except Exception: return {"offset":0}
def save(s): STATE.write_text(json.dumps(s))
def log(obj):
    LOG.parent.mkdir(parents=True,exist_ok=True)
    with LOG.open("a") as f: f.write(json.dumps(obj)+"\n")
    print(json.dumps(obj),flush=True)
# rate limits: (limit, window seconds)
hits=collections.defaultdict(collections.deque)
def allowed(key, limit, window=60):
    now=time.time(); q=hits[key]
    while q and q[0] < now-window: q.popleft()
    if len(q) >= limit: return False
    q.append(now); return True
quota_until=[0]
_reply_sem=threading.Semaphore(4)
def do_reply(cid, ctype, prompt, hist, message_id):
    """Reply in a worker thread so a slow model call never blocks
    polling (a blocked poll loop looked dead and ate updates)."""
    with _reply_sem:
        try:
            call("sendChatAction",{"chat_id":cid,"action":"typing"})
        except Exception: pass
        real_answer=True
        try:
            if time.time() < quota_until[0]: raise llm.QuotaHit("cooldown")
            answer=llm.reply(prompt, hist)
        except llm.QuotaHit:
            quota_until[0]=time.time()+3600
            real_answer=False
            answer="I have hit my free usage limit for now. Try me again in a bit."
            log({"event":"quota","chat_id":cid,"ts":int(time.time())})
        except Exception as e:
            real_answer=False
            answer="Sorry, something went wrong on my side. Try again in a moment."
            log({"event":"llm_error","chat_id":cid,"error":type(e).__name__+": "+str(e)[:200],"ts":int(time.time())})
        try:
            call("sendMessage",{"chat_id":cid,"text":answer,
                                "reply_to_message_id":message_id})
            if real_answer: memory.add(cid, "model", "Tofu", answer)
            log({"event":"replied","chat_id":cid,"chat_type":ctype,"ts":int(time.time())})
        except Exception as e:
            log({"event":"reply_error","chat_id":cid,"error":type(e).__name__,"ts":int(time.time())})
state=load(); log({"event":"start","mode":"llm-chatbot","model":llm.MODEL})
poll_errors=0
while True:
    try:
        _offset[0]=state["offset"]
        r=call("getUpdates",{"offset":state["offset"],"timeout":25,"allowed_updates":["message","my_chat_member"]},timeout=35)
        poll_errors=0
        for u in r.get("result",[]):
            m=u.get("message") or {}
            chat=m.get("chat") or (u.get("my_chat_member") or {}).get("chat") or {}
            text=(m.get("text") or "").strip()
            sender=(m.get("from") or {})
            if not sender.get("is_bot"):
                mention=("@"+BOT_USERNAME).lower() in text.lower()
                tofu_word=bool(re.search(r"(?i)(?<![\w@])tofu(?![\w])", text))
                reply_to_bot=((m.get("reply_to_message") or {}).get("from") or {}).get("username","").lower()==BOT_USERNAME.lower()
                log({"event":"update","chat_id":chat.get("id"),"chat_type":chat.get("type"),
                     "mention":mention,"tofu_word":tofu_word,"has_text":bool(text),"ts":int(time.time())})
                try:
                    if maybe_auto_allowlist(chat, sender, mention, ROOT/"allowlist.json"):
                        log({"event":"group_auto_allowlisted","chat_id":chat.get("id"),
                             "chat_type":chat.get("type"),"ts":int(time.time())})
                except Exception as e:
                    log({"event":"auto_allowlist_error","error":type(e).__name__,
                         "ts":int(time.time())})
                priv, grp = allowlists()
                cid, ctype = chat.get("id"), chat.get("type")
                in_scope = (ctype=="private" and cid in priv) or (ctype in ("group","supergroup") and cid in grp)
                go = bool(text) and in_scope and (ctype=="private" or mention or reply_to_bot or tofu_word)
                # Rolling memory: allowlisted chats only, last 50 messages,
                # 48h expiry, context.json mode 600. History read before
                # current message added so it is not duplicated.
                hist = memory.history(cid) if in_scope else []
                if in_scope and text:
                    memory.add(cid, "user", sender.get("first_name",""), text)
                if go:
                    if not (allowed(f"u{sender.get('id')}",5) and allowed(f"c{cid}",20) and allowed("global",30)):
                        log({"event":"rate_limited","chat_id":cid,"ts":int(time.time())})
                    else:
                        prompt=re.sub(r"(?i)^\s*/\w+(@"+BOT_USERNAME+r")?\s*","",text)
                        prompt=re.sub(r"(?i)^\s*tofu[,:]?\s*","",prompt.replace("@"+BOT_USERNAME,"")).strip() or "Hello!"
                        threading.Thread(target=do_reply,args=(cid,ctype,prompt,hist,m.get("message_id")),daemon=True).start()
            # Offset saved AFTER the update is handled/dispatch, so a
            # crash mid-batch replays instead of silently losing it.
            state["offset"]=max(state["offset"],u["update_id"]+1); save(state)
    except Exception as e:
        poll_errors+=1
        log({"event":"error","error":type(e).__name__+": "+str(e)[:200],
             "poll_errors":poll_errors,"ts":int(time.time())})
        if poll_errors>=20:
            log({"event":"exit_for_watchdog_restart","ts":int(time.time())})
            sys.exit(1)
        time.sleep(min(60, 2**min(poll_errors,5)) + random.uniform(0,2))
