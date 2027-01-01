import os, pathlib, sys, tempfile, time, unittest
sys.path.insert(0, str(pathlib.Path.home() / "workspace/telegram-bot"))
import memory, llm


class MemoryTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = pathlib.Path(self.dir) / "context.json"

    def test_rolling_cap_and_order(self):
        for i in range(60):
            memory.add(-1, "user", "Alex", f"msg {i}", now=1000 + i, path=self.path)
        h = memory.history(-1, now=2000, path=self.path)
        self.assertEqual(len(h), memory.MAX_MESSAGES)
        self.assertEqual(h[0]["text"], "msg 10")
        self.assertEqual(h[-1]["text"], "msg 59")

    def test_expiry(self):
        memory.add(-1, "user", "Alex", "old", now=1000, path=self.path)
        memory.add(-1, "user", "Alex", "new", now=1000 + memory.EXPIRY_SECONDS,
                   path=self.path)
        h = memory.history(-1, now=1000 + memory.EXPIRY_SECONDS, path=self.path)
        self.assertEqual([e["text"] for e in h], ["new"])

    def test_per_chat_isolation_and_truncation(self):
        memory.add(-1, "user", "Alex", "x" * 900, now=1000, path=self.path)
        memory.add(-2, "user", "Sam", "other chat", now=1000, path=self.path)
        self.assertEqual(len(memory.history(-1, now=1001, path=self.path)[0]["text"]),
                         memory.MAX_CHARS)
        self.assertEqual(memory.history(-2, now=1001, path=self.path)[0]["text"],
                         "other chat")
        self.assertEqual(memory.history(-3, now=1001, path=self.path), [])

    def test_file_mode_600(self):
        memory.add(-1, "user", "Alex", "hi", now=1000, path=self.path)
        self.assertEqual(os.stat(self.path).st_mode & 0o777, 0o600)

    def test_contents_continuity(self):
        hist = [{"role": "user", "name": "Alex", "text": "my dog is Rex", "ts": 1},
                {"role": "model", "name": "Tofu", "text": "Nice name.", "ts": 2}]
        contents = llm._contents("what is my dog called?", hist)
        joined = " ".join(c["parts"][0]["text"] for c in contents)
        self.assertIn("Alex: my dog is Rex", joined)
        self.assertIn("what is my dog called?", joined)
        self.assertEqual([c["role"] for c in contents], ["user", "model", "user"])


if __name__ == "__main__":
    unittest.main()
