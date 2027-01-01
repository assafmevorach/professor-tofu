# Release 1 • review candidate

This folder builds two standalone Worker modules locally from the four harness files. The production entry point, route and deployment scripts are unchanged. No command below deploys anything. Only the two modules named in manifest.json are release candidates. candidate.mjs is an intermediate test input.

## Reproduce the checks

From this directory use Node 24 and Python 3. Only dependency installation needs network access. Review the pinned baseline before running the simulation.

```sh
node build.mjs
node --test tests/r1.test.mjs
python -B tests/check_adapters.py
cd verification
npm install --ignore-scripts --no-audit --no-fund
node verify.mjs
```

The build refuses a changed baseline. Miniflare 4.20260730.0 loads the generated modules without changing their source. A local wrapper supplies a fake model and a barrier for concurrent deletion. All external requests are blocked. The simulator uses compatibility date 2026-07-30. Rehearse on the intended production date before deployment. Tests do not exercise actual Telegram delivery, billing, model quality or a Cloudflare control-plane rollback.

## Packages

| Output | Intended use |
|---|---|
| r1-limited.mjs | First stage and immediate fallback. Direct text, no history in inference, no new conversation content stored, no proactive replies, no photo analysis, no external search. /forget remains available on the R1 object. The timer sees null activity. |
| r1-full.mjs | Normal operation including proactive participation, explicit lasting notes, bounded history, opt-in vision and explicit search. |
| manifest.json | SHA-256 digests of both modules and pinned baseline, plus the harness fingerprint. |

Both profiles keep the same named SQLite object and support the prior router's internal request format. The translation layer discards old history writes and refuses image storage. It cannot stop an old router already running from calling its own providers. Neither package contains a generation provider or Gemini fallback. Never use the old public router as a privacy-safe fallback.

## Binding contract

Preserve the original Worker name, webhook, AI, BOT, BotState class, object name and compatibility settings. Supply WEBHOOK_SECRET and a separate ADMIN_SECRET of at least 32 characters through secure configuration. ALLOW_GROUP and ALLOW_PRIVATE each contain one chat ID. GROUP_MEMBERS holds three comma-separated participant IDs including the DM owner in a stable order. BOT_USERNAME excludes the @ sign. No IDs or tokens belong in the repository.

FREE_ONLY=confirmed is an operator attestation after checking Workers Free and the post-refresh bill. OTHER_NEURONS is mandatory, including an explicit 0 if appropriate. It reserves capacity for other usage. Reject a release if remaining capacity is uncertain. The shared ledger includes previous text counters but cannot reconstruct earlier unmetered work. First activate in a fresh UTC window with verified capacity and no competing tests. Local estimates, timeouts and a daily reserve do not guarantee a billing outcome. If a nonzero external reserve is configured, the transitional old-object text handler declines inference.

Optional SEARCH=on enables explicit /search and /weather queries. Use only public terms. VISION=on requires a secure BOT_TOKEN for addressed photos. GROUP_VISION=on additionally enables unsolicited photo assessments. Photos, captions and vision responses stay out of persistent chat history. Image generation is excluded. Recent history is chat-keyed. /remember is explicit. Older notes remain inspectable and excluded from prompts. /forget removes active context and notes and invalidates queued or pending local turns.

## Operations

See [REVIEW.md](REVIEW.md) for approval gates, the staged transition and recovery constraints. The companion adapter reads the existing local monitor or timer as text and prints a replacement for private review. The generated scripts use existing live integrations if executed. Do not run them during offline checks. Configure TOFU_PROFILE to match the serving profile and TOFU_ADMIN_SECRET to match ADMIN_SECRET in the private scheduler environment. The monitor checks release, profile, build and expected harness. The timer sends its configured group ID with the admin request. Both the router and state reject mismatches. Keep one schedule only.

## Single closed-group deployment

ACCESS_MODE=closed-group deliberately delegates participant admission to the membership of one ALLOW_GROUP. Omit GROUP_MEMBERS in this mode. Private chats default to off. OWNER_DM=on enables only the single positive Telegram user ID in ALLOW_PRIVATE. The sender and private chat must both match it. Notes, recent messages and /forget are scoped to the chat. Inference shares the existing spending limits. Any new human group member would be included. Use the explicit roster instead if membership changes. The router computes chat-scoped pseudonyms without sending numeric sender IDs to inference. Rotating the webhook secret changes the labels.

For the existing timer only, TIMER_COMPAT=on in this mode accepts the existing Telegram webhook credential and the exact configured group ID on /admin/state. It reports null or a synthetic six-hour cutoff so the timer can decide whether to revive. It cannot return actual activity time, notes or history. Do not run a second schedule. Disable this option once the timer uses the separate admin credential.

## Optional remote inference on a separately authorized Workers AI account

For this mode set INFERENCE_MODE=account, HOST_FREE=confirmed, TRIAL_BUDGET=one-time, and the destination account identifier in TOFU_INFERENCE_ACCOUNT. Store its dedicated, tightly scoped API token as TOFU_INFERENCE_TOKEN, a Worker secret. Never put values in Git, logs or chat. Set OTHER_NEURONS to the planned reserve. Do not configure a local AI binding for this mode. No automatic failover or retry on errors or exhausted quotas. The remote endpoint is fixed to the Gemma model and rejects redirects. Chat state remains on the hosting account.

Before each inference the existing 8,000 estimated daily limit is checked. An additional durable experiment counter reserves 2,500 Neurons for up to 256,000 input and 900 output tokens. On known usage it keeps the larger of the estimate and reported charge. Failures and missing metering retain a conservative hold. The 640,000-Neuron lifetime allowance is independent of the daily counter and corresponds to $7.04 if every unit incurs the published $0.011/1,000 overage rate. This is an application control, not a provider billing limit. It excludes subscriptions, unrelated account use and any calls made outside this integration. Review pricing and monitor usage. Never reset the experiment counter, change its namespace or roll back the ledger to extend it.

Use the same inference account and budget on both profiles. Validate the authenticated destination with a synthetic request before serving traffic. Health must show inference=account, the expected profile and the new manifest build identity. The transition handler refuses cross-account inference on a legacy object because it cannot reserve the lifetime budget. Require the compatible object before relying on availability.
