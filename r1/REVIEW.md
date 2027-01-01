# Independent release review

Follow only with separate operator authorization. Closed-group mode has no private chat replies. Excluding private chats does not remove historical private notes.

## Evidence to reproduce

- Verify the baseline and both artifact digests in the generated manifest. Run the offline checks from README. Inspect the two packaged modules for prohibited provider calls or unapproved routes.
- The raw router and original object mismatch is the negative control. The harness reproduces the failures and then checks both directions of every adjacent staged pairing. Directly jumping between the original and full packages is unsupported.
- Verify the sixth direct request is rate limited, duplicate IDs stay suppressed, new turns get replies after rollback and the budget survives switching. The timer must receive null activity in limited mode. Test that both profiles reject missing credentials and that no admin route returns history.
- Hold an inference open, clear via the older interface and let the result resume. Require no stale answer or stored context. Test the reverse direction and idle expiry. A real object eviction, webhook retry timing and external API quality remain operational uncertainties.
- The bridge refuses fresh old-router claims without marking them seen. The pinned old caller fails on the empty response so Telegram can retry on the new router. The simulator maps that uncaught error to 502. Actual upstream retry timing is unverified. Drain old calls that passed dedupe before transition, since they can still invoke their own providers. Mixed release profiles or mismatched build fingerprints must return unhealthy until both layers agree.
- The old object cannot atomically perform a full deletion. If a limited router sees that older object it returns 503 on /forget so Telegram can retry. No deletion acknowledgment is sent before the compatible handler is available. Old protocol dedupe can also suppress a retry after a crash. Confirm this transition risk is acceptable.

## Owner-approved rollout only

1. Recheck the actual current deployment and independent rollback eligibility, Free subscription, refreshed charges, remaining budget and compatible class bindings. Verify the code behind the live router matches the reviewed protocol. Preserve the exact serving version as an emergency option. Avoid migrations, storage recovery, route changes, polling and webhook resets.
2. Rehearse on a matching compatibility date with synthetic events. Require an independent review of secret separation, rate caps, direct replies, late callbacks, current budget and approval for the switch, smoke test and immediate rollback. Keep the current version serving while preparing replacements.
3. In a quiet window after the UTC reset, switch to limited first. Check the health profile and fingerprint, unchanged webhook destination and backlog, and build digest against the manifest, then verify authentication rejects an unsigned request. In closed-group mode DMs must be ignored. Exercise that behavior offline, never send a group probe and use aggregate signals with no chat content. Keep the monitor aligned. Do not advance if the old state handler is still serving. No group test.
4. Only after limited is proven healthy, switch to full. Verify the same signals. On an authentication, storage, provider, billing or duplicate-delivery anomaly, or a failed health check after the version transition settles, immediately reselect the proven limited version. Recheck profile, build, quota and error counts. DM silence is expected in closed-group mode. If limited itself fails during the first stage, follow the owner's preapproved emergency decision. The original version still has old provider, admin and image behavior.
5. Never roll data back as part of a code rollback. A code switch cannot undo a delivered message or guarantee that an in-flight reply arrived. No promise of zero downtime. Observe again at 1, 5, 15 and 60 minutes and after the next budget reset.

## Deletion and recovery

A persisted per-chat message cutoff suppresses older delayed updates. Legacy clear requests without a message ID use a conservative timestamp cutoff. Active-store deletion does not erase Telegram copies, already dispatched requests or recoverable provider history. No snapshot restoration is part of this rollout. Any future recovery must keep restored content isolated. Reapply and verify all subsequent deletions before serving it. If a complete deletion record is unavailable, discard restored messages, notes and media before any reads, inference or outbound access. Never restore a stale budget ledger or dedupe state into service.
