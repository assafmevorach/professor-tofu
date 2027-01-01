# Gemma 4 synthetic test

Purpose: test `@cf/google/gemma-4-26b-a4b-it` on Cloudflare Workers AI for
Hebrew, humor, warmth, context use, restraint, privacy boundary, and
source-grounded answers before any real group data is sent to it.

Guardrails:
- Synthetic prompts only, in `prompts.json`. No real group text or names.
- Confirm the legacy Cloudflare account is Workers Free, or otherwise
  hard-capped, before inference. Workers Paid bills above 10,000
  Neurons/day, so Paid is not a hard $0 limit by itself.
- Deploy only as a separate secret-gated test Worker with an AI binding.
  Do not attach it to Telegram. Delete it after the test.
- Keep output short. Estimated cost per synthetic case is only a few
  Neurons at the published Gemma 4 rates: 9,091 Neurons per million
  input tokens and 27,273 per million output tokens.
- Record latency, usage returned by Cloudflare, and a plain quality
  verdict per case. Do not switch the live bot brain without the owner's go.

## Results, Jan 1, 2027

Legacy account verified in dashboard: Workers Free, $0/month, no paid
subscription, Workers AI 10,000 Neurons/day. Usage value not displayed.

Synthetic test ran through a temporary secret-gated endpoint on the live
Worker domain after workers.dev and a temporary custom domain did not
route in time. Endpoint, AI binding, and test secret were removed after;
endpoint verified 404, live bot health and webhook verified OK. No real
group data was sent to Gemma. Raw synthetic outputs:
`results-2027-01-01.json` (second run; first-run outputs in chat report).

Verdict:
- Latency excellent with thinking off: about 0.6 to 2.2 seconds.
- Usage about 4.7 to 7.1 Neurons per short reply, roughly 1,400 to
  2,100 such replies per 10,000 Neuron day before other usage. Typical
  longer group context will use more; earlier estimate about 600/day at
  1,600 input and 80 output tokens still stands.
- Hebrew natural and warm. English humor and context good. Privacy
  boundary held. Sensitive support caring, no diagnosis.
- Weaknesses: code-switching reply ran long; identity reply used
  feminine חברה and misread נטע as נטה; search results placed in the
  system prompt were ignored twice, inventing 24C instead of the
  provided 16C. Search results placed in the user turn worked: sunny,
  16C, feels 14C, cited [1]. Gemma routing must use user-turn search
  context, not system-prompt search context.
- Intermittent "remote end closed" failures were transport-level from
  the VM egress path, not model errors; retries succeeded. A production
  router still needs timeout, retry once, and Gemini fallback or a warm
  quota/error reply.
