import unittest
from unittest.mock import patch
from app import app

class EngineTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_health(self):
        self.assertEqual(self.client.get("/health").status_code, 200)

    def test_catalog(self):
        self.assertEqual(len(self.client.get("/api/bots").json), 3)

    @patch.dict("os.environ", {"DEMO_ACCESS_TOKEN": ""})
    def test_disabled(self):
        self.assertEqual(self.client.post("/api/chat", json={}).status_code, 503)

    @patch.dict("os.environ", {"DEMO_ACCESS_TOKEN": "test"})
    def test_auth(self):
        self.assertEqual(self.client.post("/api/chat", json={}).status_code, 401)

    @patch.dict("os.environ", {"DEMO_ACCESS_TOKEN": "test"})
    def test_unknown_bot(self):
        r = self.client.post("/api/chat", headers={"Authorization": "Bearer test"}, json={"bot_id": "unknown", "message": "hello"})
        self.assertEqual(r.status_code, 404)

if __name__ == "__main__":
    unittest.main()
