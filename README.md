# Professor Tofu

A Telegram group member with a soul, memory, and agency. She/her, a professor, super intelligent, super funny, sharp wit, playful and a little messy, never sloppy about facts or who said what.

## Harness

IDENTITY.md, SOUL.md, MEMORY.md, and AGENTS.md are the single source of truth. Deploy embeds all four verbatim into the system prompt and stamps a harness hash in the health endpoint, so the live bot provably runs exactly these files.

MEMORY.md is the mechanism template only. Live learned memory is stored per chat in a Cloudflare Durable Object, isolated by chat, learned only from that chat, inspectable with /memory, /people, /threads, clearable with /forget. No learned group content lives in this repo.

## Architecture

- Cloudflare Worker webhook, Durable Object SQLite state, no bot token in the Worker, replies return as webhook response method.
- Brain: Gemma 4 26B A4B on Workers AI primary, estimated Neuron self-cap below the free allocation, Gemini 2.5 Flash fallback.
- Reads every group message, assesses whether she has something real to add, silence is a choice. Explicit mention, name, reply, or command always answers.
- Speaker identity labeled on every history line and current message.
- Recent context last 50 messages, 48 hours. Learned notes persist until cleared.
- Internet search Worker-side with citations, honest fallback.
- Revives dying conversation occasionally with guessed-interest intellectual topics: AI, philosophy, art, coffee, food, veganism.
- Image generation and public repo file reading when asked.
- Daily private review of identity, soul, memory, and agents files for drift, bloat, missing rules, and compaction.

## Privacy

Allowlisted chats only. No cross-chat memory. No private data beyond what was said in that chat. Secrets only as Worker secrets, never in this repo. Learned memory never committed.

## Run your own

Create a bot with BotFather, set privacy mode off if she should read the group, create allowlist.json from allowlist.example.json, add GEMINI_API_KEY as a Worker secret, set CF_ACCOUNT_ID and CF_ZONE_ID, run worker/deploy.py, set the Telegram webhook to your Worker domain with the generated webhook secret.

Requirements and current state: REQUIREMENTS.md. This repo is meant to build this type of bot.
