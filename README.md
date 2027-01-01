# Professor Tofu

A Telegram group bot that can join a conversation, remember selected preferences and leave space for people to talk. This repository shares the engine, example prompts and synthetic tests. Each installation supplies its own personality.

## Try it offline

Use Node 24. From the repository root run

```sh
node r1/build.mjs
node --test r1/tests/r1.test.mjs
node r1/tests/profile.mjs
```

These checks use local fixtures. [Release notes](r1/RELEASE-2.md) explain learning, its limitations, and the optional rollback simulation. The current source is [r1/worker/worker.js](r1/worker/worker.js). The root Python scripts and worker/ directory document the original prototype. Its deployment scripts contain placeholders and are unsuitable for production. The simulation still exercises the earlier Worker for compatibility.

## Bring your own personality

Copy the [four examples](templates/) into a separate private checkout. Rename each file from NAME.example.md to NAME.md. Keep that directory outside this repository. From here run

```sh
node r1/build.mjs --profile ../my-private-profile
```

Private output goes to the profile's .build/ directory. Ignore that directory in its repository. Use a reviewed engine revision. Build scripts can read the supplied files. The command never deploys or pushes. The runtime receives exactly IDENTITY, SOUL, MEMORY and AGENTS. Keep ADMIN.md, deployment notes and evaluations separate.

## How it works

1. A Worker authenticates Telegram webhooks and checks the allowed chat before processing a message.
2. A SQLite Durable Object handles deduplication, chat history, rate limits and a shared inference budget.
3. The Worker passes selected context to Gemma. It can skip a turn, answer a direct question or offer a short contribution.
4. With R2 enabled, bounded rules recognize certain preferences and open plans. The bot can miss phrasing and misunderstand jokes. It never retrains the model.

## Privacy and costs

The /repo command in this build serves only public examples. The model sees runtime prompt text and could repeat it. Never put secrets, chat transcripts, real names or administrative details in prompts. Store credentials and chat allowlists as Worker secrets. Keep learned memory in the database. Group command responses are visible to the group. Closed group mode trusts group membership. Obtain consent before enabling it.

Use /learning off to clear your automatic notes and opt out in that chat. /forget resets the chat's active memory. Telegram messages and provider recovery history are separate. During recovery avoid reintroducing forgotten data.

Review provider terms and usage before going live. Application budgets are estimates and do not control account-wide billing. This repository has no automatic deployment. For the technical history see [the review log](REVIEW-LOG.md) and [the original requirements](REQUIREMENTS.md).
