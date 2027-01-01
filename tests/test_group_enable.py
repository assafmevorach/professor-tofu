import json, pathlib, sys, tempfile, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from group_enable import maybe_auto_allowlist, OWNER_USER_ID

GROUP = {"id": -100123, "type": "supergroup"}
OWNER = {"id": OWNER_USER_ID, "is_bot": False}
STRANGER = {"id": 999, "is_bot": False}

class AutoAllowlist(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = pathlib.Path(self.dir) / "allowlist.json"
        self.path.write_text(json.dumps(
            {"group_chat_ids": [], "private_chat_ids": [OWNER_USER_ID]}))

    def groups(self):
        return json.loads(self.path.read_text())["group_chat_ids"]

    def test_owner_mention_allowlists(self):
        self.assertTrue(maybe_auto_allowlist(GROUP, OWNER, True, self.path))
        self.assertEqual(self.groups(), [-100123])
        # private allowlist preserved
        data = json.loads(self.path.read_text())
        self.assertEqual(data["private_chat_ids"], [OWNER_USER_ID])

    def test_stranger_cannot_claim(self):
        self.assertFalse(maybe_auto_allowlist(GROUP, STRANGER, True, self.path))
        self.assertEqual(self.groups(), [])

    def test_owner_without_mention_no(self):
        self.assertFalse(maybe_auto_allowlist(GROUP, OWNER, False, self.path))
        self.assertEqual(self.groups(), [])

    def test_private_chat_no(self):
        chat = {"id": OWNER_USER_ID, "type": "private"}
        self.assertFalse(maybe_auto_allowlist(chat, OWNER, True, self.path))
        self.assertEqual(self.groups(), [])

    def test_no_duplicate(self):
        self.assertTrue(maybe_auto_allowlist(GROUP, OWNER, True, self.path))
        self.assertFalse(maybe_auto_allowlist(GROUP, OWNER, True, self.path))
        self.assertEqual(self.groups(), [-100123])

    def test_bot_sender_no(self):
        bot = {"id": OWNER_USER_ID, "is_bot": True}
        self.assertFalse(maybe_auto_allowlist(GROUP, bot, True, self.path))

if __name__ == "__main__":
    unittest.main()
