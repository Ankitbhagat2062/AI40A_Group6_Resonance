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

    def test_signup_calculators_quiz_blog_and_profile_crud(self):
        # 1. Signup
        res = self.client.post(
            "/signup",
            data={
                "name": "Tester",
                "email": "tester@resonance.pet",
                "password": "Password123!",
                "confirm_password": "Password123!",
            },
            follow_redirects=True,
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Tester", res.data)

        # 2. Calculators
        for slug, payload in [
            ("dogage", {"years": "4", "months": "6", "size": "large"}),
            ("dogfood", {"weight_lbs": "55", "life_stage": "adult_neutered", "activity_level": "moderate", "kcal_per_cup": "380"}),
            ("doggrowth", {"age_weeks": "20", "current_weight_lbs": "28", "size_class": "large"}),
            ("dogname", {"style": "nature", "gender": "all", "coat": "golden"}),
            ("dogpregnancy", {"breeding_date": "2026-11-10"}),
            ("puppyweight", {"age_weeks": "14", "current_weight_lbs": "18", "size_class": "large"}),
        ]:
            r = self.client.post(f"/calculator/{slug}", data=payload, follow_redirects=True)
            self.assertEqual(r.status_code, 200, f"Calculator {slug} failed")

        # 3. Quiz flow: start -> submit -> result email -> /quiz shows completed -> restart
        q_home = self.client.get("/quiz")
        self.assertIn(b"Start Quiz", q_home.data)

        q_submit = self.client.post(
            "/quiz/start",
            data={
                "home_space": "apartment",
                "exercise_daily": "light",
                "experience": "first_time",
                "size_pref": "small",
                "grooming": "minimal",
                "household": "solo_couple",
                "climate": "temperate",
                "companionship": "velcro",
            },
            follow_redirects=True,
        )
        self.assertEqual(q_submit.status_code, 200)
        self.assertIn(b"Receive Your Top 3 Breed Report", q_submit.data)

        q_email = self.client.post(
            "/quiz/result",
            data={"recipient_name": "Tester", "recipient_email": "tester@resonance.pet"},
            follow_redirects=True,
        )
        self.assertEqual(q_email.status_code, 200)
        self.assertIn(b"Formatted Email Dispatch Preview", q_email.data)

        q_done = self.client.get("/quiz")
        self.assertIn(b"Quiz Already Completed", q_done.data)
        self.assertIn(b"Restart Quiz", q_done.data)

        # 4. Blog reading
        b_idx = self.client.get("/blog")
        self.assertEqual(b_idx.status_code, 200)
        b_art = self.client.get("/blog/canine-longevity-epigenetics")
        self.assertEqual(b_art.status_code, 200)

        # 5. Profile analytics & dog CRUD
        p_add = self.client.post(
            "/profile/dogs/add",
            data={"dog_name": "Oakley", "breed": "Whippet", "age_months": "18", "weight_lbs": "32.0", "notes": "Fast sprinter"},
            follow_redirects=True,
        )
        self.assertEqual(p_add.status_code, 200)
        self.assertIn(b"Oakley", p_add.data)
        self.assertIn(b"Most Used Tools", p_add.data)
        self.assertIn(b"Most Read Articles", p_add.data)

    def test_custom_error_pages(self):
        r404 = self.client.get("/does-not-exist-xyz")
        self.assertEqual(r404.status_code, 404)
        self.assertIn(b"Page Not Found", r404.data)

        r403 = self.client.get("/test-403")
        self.assertEqual(r403.status_code, 403)
        self.assertIn(b"Access Restricted", r403.data)


if __name__ == "__main__":
    unittest.main()