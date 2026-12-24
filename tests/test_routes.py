import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from config import Config


class TestConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    DB_ENGINE = "sqlite"


class ResonanceRouteTests(unittest.TestCase):
    
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        TestConfig.SQLITE_PATH = self.db_path
        self.app = create_app(TestConfig)
        self.client = self.app.test_client()

    def tearDown(self):
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_public_pages_and_protected_redirects(self):
        for route in ("/", "/about", "/contact", "/privacy", "/terms"):
            res = self.client.get(route)
            self.assertEqual(res.status_code, 200, f"Expected 200 for {route}")
            self.assertIn(b"Frequently Asked Questions", res.data)
            self.assertIn(b"Most Used Calculators", res.data)
            self.assertIn(b"Start Reading", res.data)

        for protected in ("/calculators", "/calculator/dogage", "/quiz", "/blog", "/profile"):
            res = self.client.get(protected, follow_redirects=False)
            self.assertEqual(res.status_code, 302, f"Expected 302 redirect for {protected}")
            self.assertIn("/login", res.headers["Location"])

if __name__ == "__main__":
    unittest.main()