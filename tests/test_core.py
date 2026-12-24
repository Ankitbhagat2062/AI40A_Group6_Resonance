import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.services.calculators import (
    calculate_dog_age,
    calculate_dog_food,
    calculate_dog_growth,
    calculate_puppy_weight,
    calculate_dog_pregnancy,
    generate_dog_names,
)
from app.services.quiz_engine import evaluate_breed_quiz


class ResonanceLogicTests(unittest.TestCase):
    def test_dog_age_scaling(self):
        young = calculate_dog_age(1, 0, "medium")
        self.assertEqual(young["human_years"], 15.0)
        self.assertEqual(young["life_stage"], "Adolescence")

        senior_giant = calculate_dog_age(7, 0, "giant")
        senior_small = calculate_dog_age(7, 0, "small")
        self.assertGreater(senior_giant["human_years"], senior_small["human_years"])
        self.assertEqual(senior_giant["life_stage"], "Senior Years")

    def test_dog_food_rer_and_mer(self):
        res = calculate_dog_food(weight_lbs=50, life_stage="adult_neutered", activity_level="moderate")
        self.assertGreater(res["daily_kcal"], res["rer_kcal"])
        self.assertGreater(res["cups_per_day"], 1.0)
        self.assertEqual(res["meals_per_day"], 2)

    def test_growth_and_puppy_weight(self):
        growth = calculate_dog_growth(age_weeks=16, current_weight_lbs=22.0, size_class="large")
        self.assertGreater(growth["projected_adult_lbs"], 22.0)
        self.assertTrue(0 < growth["maturity_percent"] < 100)

        pred = calculate_puppy_weight(age_weeks=16, current_weight_lbs=22.0, size_class="large")
        self.assertEqual(len(pred["checkpoints"]), 4)
        self.assertLess(pred["range_low_lbs"], pred["estimated_lbs"])
        self.assertGreater(pred["range_high_lbs"], pred["estimated_lbs"])

    def test_pregnancy_gestation_schedule(self):
        res = calculate_dog_pregnancy("2026-11-10")
        self.assertEqual(len(res["milestones"]), 6)
        self.assertIn("Trimester", res["trimester"])

    def test_dog_name_generator(self):
        res = generate_dog_names(style="nature", gender="all", coat="golden", count=5)
        self.assertTrue(len(res["names"]) >= 1)
        for item in res["names"]:
            self.assertEqual(item["style"], "nature")

    def test_quiz_engine_returns_top_3(self):
        result = evaluate_breed_quiz({
            "home_space": "apartment",
            "exercise_daily": "light",
            "experience": "first_time",
            "size_pref": "small",
            "grooming": "minimal",
            "household": "solo_couple",
            "climate": "temperate",
            "companionship": "velcro",
        })
        self.assertEqual(len(result["top_3"]), 3)
        self.assertGreaterEqual(result["top_3"][0]["score"], result["top_3"][1]["score"])
        self.assertIn("French Bulldog", [b["name"] for b in result["top_3"]])


if __name__ == "__main__":
    unittest.main()