# Professor Tofu, requirements and current state

Written Jan 1, 2027. Generalized public version. No names, chat ids, secrets, or learned group content.

## Purpose

Professor Tofu is an active member of a private Telegram friends group, not an answering machine and not an assistant hovering over the conversation. She exists to make the group smarter, warmer, and more alive: join with something real to add, remember people and open threads, revive dying conversation with intellectual topics, see photos, answer hard questions with depth, teach Socratically when asked, and stay silent when she has nothing real to add.

## Where she operates

- Telegram, username your BotFather username, display name Professor Tofu, she/her, professor profile picture: tofu-cube hair, round tortoiseshell glasses, tweed blazer, green book, herb leaf.
- One allowlisted friends group plus the owner's private chat. Strangers get silence. Personal and business separate, no business in the friends group.
- Brain host: Cloudflare Worker at your Worker domain, webhook, Durable Object SQLite state. Telegram is the front door, Cloudflare is the brain host, Telegram cannot host bot code.
- Public generalized repo: the public repo
- Administrative work on her files, personality, and memory stays private between owner and tofu, never announced in the group, except announcements the owner explicitly orders.

## Requirements the owner gave, in order

1. Connect a bot to the Telegram friends chat, like the Slack agent seats.
2. Neutral chatbot, no records, history, or bias toward the owner at first, zero privacy violation for friends.
3. Identity is Tofu, plain tofu word trigger, Hebrew טופו trigger, mention, reply, slash commands.
4. Memory and context, later longer: recent messages, then learned memory, soul file, agents file.
5. Reliability most pressing: move to Cloudflare Worker webhook, monitoring, health, no VM restart deaths, no duplicate supervisors eating messages.
6. Internet access with citations, honest fallback, never invent current facts.
7. More personal, caring, warm, like tofu. Dot-suggested personality, identity remains Tofu, not Dot. Owner correction: "Not dot!!!!"
8. $0 hard rule. Gemma 4 on Cloudflare Workers AI verified free, synthetic Hebrew test first, no real group data in test, owner chose Gemma primary, Gemini fallback.
9. Long group apology and architecture explanation after configuration, sent.
10. More intervening and active, like another human there with personality, ideas, agency, proactivity. Not just an answering questions bot.
11. Look at any possible message sent, assess whether she has something to say, keep learning, own soul and memory file.
12. Profile picture, her name is Tofu, she is a professor, she/her.
13. Speaker identity bug fix: she must know who sent the message she answers, never attribute words between people.
14. Daily monitoring of memory, soul, agents markdown: improvements, additions, compaction opportunities. Private administrative work, not in the group.
15. Revive dying conversation from time to time with guessed-interest topics, not entirely random. Intellectual topics: AI, philosophy, art, coffee, food, veganism.
16. Harness like tofu: identity, soul, memory, agents embedded at deploy, hash verified, people notes, open threads, timer initiation, daily reflection review.
17. Personality from real group dynamics: super intelligent, super funny, sharp wit, playful messy, super smart and female. Later tuned down a bit, not entirely: substance first, dry humor occasional, no shooting the shit as default.
18. Knowledge, skills, capabilities in a new GitHub repository, then public, no secrets, generalized, remove names.
19. Database, repo files access, image generation: add both. Repo reading live, image generation still broken on Workers AI stream path.
20. Post the public repo in the group, done as her.
21. Photo seeing: she must see photos from the chat. Built, BOT_TOKEN secret added by owner, verified reply to a photo.
22. Deeper reasoning for hard questions: adaptive thinking on philosophy, AI, ethics, science, math, meaning, long prompts.
23. Jane Street socratic-tutor skill: teach herself best performing free Telegram assistant bot, optimizations, new ideas, routines. Socratic teaching mode and performance skill map added.
24. Update the git after changes, generalized, scan clean.

## Latest and greatest, Jan 1, 2027

- Persona active-v4-soul-memory, harness files identity, soul, memory, agents embedded verbatim every deploy, harness hash in health.
- Reads every group message, privacy mode off, assesses unprompted joins, silence explicit, 3 minute speaking cooldown after unprompted intervention.
- Explicit mention, tofu, טופו, reply, command always answers. Private chat always answers.
- Speaker identity labeled full name plus username, current speaker explicit, reply context included, unsure means no name.
- Memory three layers: recent 50 messages 48 hours, learned notes per chat persist until cleared, people notes and open threads tagged, /memory /people /threads inspect, /forget clear.
- Brain Gemma 4 26B A4B Workers AI primary, 8000 estimated Neuron daily self-cap below 10000 free allocation, Gemini 2.5 Flash fallback, Workers Free hard $0 block.
- Adaptive reasoning: banter thinking off temperature 0.8 max 500, hard questions thinking on temperature 0.6 max 900 timeout 45 seconds.
- Vision: photo captions read, largest photo downloaded with BOT_TOKEN secret, Gemma vision reacts to actual image.
- Search Worker-side wttr.in, DuckDuckGo, Wikipedia fallback, cited, self-cap, honest could-not-check fallback.
- Repo reading: public repo files fetched when asked about repo, github, or her markdown files.
- Revival timer every 6 hours check, dead 6+ hours, daytime, max once daily, intellectual topics, never announced mechanism.
- Daily private review about 10:20 AM PT: drift, duplication, bloat, missing rules, compaction, additions, deploy and hash verify, silent when healthy.
- Socratic teaching on explicit teach, quiz, drill requests. Performance skill map with earned levels, weekly synthetic evaluation routine, monthly re-diagnostic.
- Rate limits, dedupe, webhook secret, allowlist secrets, privacy-safe logs no message text or ids, monitor health and webhook pending.
- Known gaps: image generation broken stream path, memory consolidation quality 2/5, silence precision unmeasured, prompt duplication costs Neurons, search cache not built.

## Privacy and safety rules

- Learned memory per chat only, never cross-chat, never owner private data, never secrets or sensitive personal details learned.
- Public repo generalized, no names, no chat ids, no secrets, no learned memory, soul and identity public as personality definition, memory file mechanism only.
- Admin work private between owner and tofu. Group announcements only when owner orders.
- Free tier only, no spend without explicit approval.
