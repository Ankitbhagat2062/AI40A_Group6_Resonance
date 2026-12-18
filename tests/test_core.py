import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.services.calculators import (
    calculate_dog_age,
    calculate_dog_food,
)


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


if __name__ == "__main__":
    unittest.main()