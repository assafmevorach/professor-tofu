# Release 2 • first candidate

Built from the previous Worker and harness. The R2 switch defaults to off. Keep both profiles on the same owner DM setting and inference configuration. No new provider, scheduled model call, database migration or separate budget is needed.

## What changes

* Direct messages from the configured owner still work without a trigger. Group and private context remain separate. Group answers to commands are visible to the group, including inspection of the requester's notes.
* Strict Hebrew and English first-person patterns recognize a short list of food, coffee, art, AI and philosophy topics. Automatic records store canonical values and times. Recent message history remains separate. A stated interest or a style correction lasts up to 90 days, a plan up to 14 days. Each speaker has their own bounded store. Repeating a statement refreshes its age. No automatic name, relationship, health, address or free-form profile extraction.
* Try “I like espresso”, “אני רוצה לקנות מטחנה”, “Tofu, keep it short”, “טופו, בלי בדיחות” or “Tofu, stop interrupting”. “Tofu, join in again” reverses quiet mode for that speaker. “I bought a grinder” closes the corresponding plan. Wording outside the patterns may be missed. These rules cannot detect all irony or sensitive contexts.
* /people and /threads include the sender's automatic cues and any matching shared manual notes. /learning off removes the sender's cues and disables automatic learning for that speaker in that chat. It leaves recent context and manual notes intact. /learning on resumes it. /forget clears chat-wide notes and recent context, preserving learning opt-outs. Telegram messages and provider recovery history remain outside this operation.
* After six hours a matching topic can prompt a follow-up. A delivered response using that opportunity consumes one daily slot per chat. Existing social caps still apply. No new timer sends messages. Quiet cases and feedback acknowledgments can skip inference entirely.
* Personality guidance asks for a clear position and a real objection on difficult questions, short everyday Hebrew, occasional dry wit and diagnostic tutoring on request. These are behavioral goals. Simulated replies verify routing but cannot score actual taste or reasoning.

## Acceptance and rollback

Run node build.mjs, node --test tests/r1.test.mjs and python3 -B tests/check_adapters.py here. From verification run node verify.mjs with R1_BASELINE set to the absolute path of the full artifact built at e0664cd. Its checksum is pinned. The downgrade exercise creates synthetic notes, switches to the prior full artifact, clears memory there and switches forward. Network access is intercepted locally.

Use the identical full artifact for both versions. Set R2=off on the fallback and R2=on on the candidate. Preserve the original namespace, owner access, inference and spending controls. Verify all bindings and the manifest before switching. Generate the monitoring adapter against the same manifest and set TOFU_RELEASE=r2 for the candidate or r1 for fallback. Check the profile, release, build, harness and readiness after each transition. Prefer the compatible off version for rollback because it continues to expire and erase structured records. A pre-R2 emergency rollback cannot read the new records and does not physically purge them until an R2-aware build runs again. Never restore old chat state to roll back code.

Before claiming conversational quality, evaluate original synthetic conversations in both languages. Score whether a contribution adds information, attributes the right speaker, avoids intrusive humor and drops a closed topic. Check that a dissenting view changes when supplied better evidence. Do not put real chat transcripts in fixtures or reports.
