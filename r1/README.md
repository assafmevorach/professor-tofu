# Release 1 review candidate

This directory is an isolated experiment against commit 458bd05. The normal Worker entry point and deployment scripts are unchanged. Do not deploy the simulation or the standalone candidate as a rolling upgrade.

## Offline verification

Use Node 24. The first two commands require no dependencies. The npm install downloads the local simulator. All inference, Telegram updates and storage in the tests are synthetic.

```sh
cd r1
node build.mjs
node --test tests/r1.test.mjs
cd verification
npm install --ignore-scripts --no-audit --no-fund
node verify.mjs
```

The simulator checks the SHA-256 of the baseline before running it. Inspect a changed baseline before updating that check. Miniflare 4.20260730.0 runs workerd at compatibility date 2026-07-30. Production compatibility dates can differ. No account login or credentials are needed. Never configure a remote binding for these tests.

## Findings

- A clean switch to R1 and back preserved completed update IDs and fresh replies in local SQLite.
- Serving one version of the router with the other version of the state object fails. The old router expects separate dedupe, history and rate routes. R1 expects a single turn route. A successful retry after the switch does not guarantee delivery.
- The experimental bridge retains the old internal protocol while adding the new one. The test pairs it with each router, switches back, verifies dedupe and checks the shared inference reservation. It simulates version combinations, not a live rollout or an in-flight object eviction.
- The candidate removes automatic model-provider fallback. It uses an operator Free-plan attestation, estimated reservations and a separate social limit. It cannot verify billing or account-wide usage. Never treat the estimate as a spend guarantee.
- R1 filters senders before storage, separates DM and group by chat key, uses explicit lasting notes and external search, and supports opt-in vision. Image generation is off. The original harness contains broader behavior descriptions. The new runtime policy takes precedence.

## Release gates

Keep this branch for review. The test harness injects a fake model. A production bridge still needs packaging, review of old-router privacy and provider paths, overlap tests with requests already in flight, confirmation of matching bindings, account usage and return-version eligibility, and matching health and scheduler clients. The old router can still invoke its legacy fallback if configured. A code rollback cannot restore deleted data or undo disclosure. Avoid any migration or webhook change during this transition.
