# Telegram bot Worker migration security audit, Jan 1, 2027

## Verdict
Proceed with conditions. Worker webhook removes VM-restart death, the
main reliability failure. Two secrets cannot move automatically and
must not be copied through chat, files, or logs.

## Key finding: surrogate secrets cannot be exported
Telegram bot token and Gemini key live in Muse secure storage as
surrogates. Raw values are not available to tofu, by design. Therefore:
- Bot token: NOT needed in the Worker. Replies go back as the webhook
  response method (sendMessage), which Telegram executes. No bot token
  in Cloudflare at all. Tradeoff: no typing indicator, no proactive
  messages from the Worker.
- Gemini key: needed as a Worker secret for the brain. the owner must add
  a dedicated free-tier AI Studio key directly in the Cloudflare
  dashboard secret field. It never passes through chat or the VM.
  Use a project with no billing attached so abuse cannot bill; free
  tier fails closed. Restrict the key to the Generative Language API.

## Risks and mitigations
1. Public webhook endpoint. Mitigation: Telegram secret_token header
   (X-Telegram-Bot-Api-Secret-Token), generated 32-byte random, stored
   as Worker secret and 600 on VM, constant-time compare, POST only,
   one path, 64 KB body cap. Unauthenticated requests get 403.
2. Spoofed updates with stolen secret. Mitigation: chat allowlist
   (private + friends group only, ids stored as Worker secrets, not
   in code), trigger words, rate limits in Durable Object
   (5/user/min, 20/chat/min, 30/global/min), update_id dedupe.
3. Memory exposure. Durable Object SQLite holds last 50 messages per
   chat, 48h expiry, same as VM. Cloudflare account compromise exposes
   recent group context and the Gemini key. No the owner private data,
   files, or long-term memory in the Worker. Group already told bot
   keeps short rolling context; longer window (50/48h) to be announced.
4. Cost. Workers Free 100k requests/day, Durable Objects free tier,
   Gemini free tier. Exceeding fails closed, no billing. No paid
   model fallback in Worker (OpenRouter backup stays VM-only; its key
   is also surrogate-only).
5. Broad Cloudflare API token still active (verified Jan 1). It can
   deploy Workers on all accounts. Mitigation after cutover: the owner
   deletes it in dashboard; future deploys need a narrow token
   (Workers Scripts Edit, the account only).
6. Cutover risk. Webhook and getUpdates are mutually exclusive.
   VM supervisor/watchdog stay installed as fallback. Rollback:
   deleteWebhook via surrogate, restart supervisor. One script.
7. Prompt injection from group members. Same as today: neutral
   stateless brain, no tools, no shell, no private data to leak.
   Worst case is a silly reply or quota burn, rate-limited.

## Residual
Cloudflare becomes a trusted holder of recent group context and the
Gemini key. That is the price of always-on. VM route kept proven
until Worker replies are verified live in the group.
