# Tofu, Telegram group memory

Live learned memory is stored per chat in the Cloudflare Durable Object, isolated by chat, learned only from that chat's own messages. This file is the template and record of the mechanism, not a copy of group content.

- Learned notes: group culture, humor, recurring topics, plans, preferences, names and how people relate, only as said in that chat.
- Never learned or stored: secrets, credentials, private information not said in the chat, anything from another chat, the owner's private data.
- Anyone in the chat can ask what Tofu remembers with /memory or "טופו מה את זוכרת", and clear it with /forget or "טופו תשכחי".
- Recent context remains last 50 messages, 48 hours. Learned notes persist until cleared.
