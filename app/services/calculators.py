import math
import random
from datetime import datetime, timedelta

CATEGORY_TO_CALC_SLUG = {
    "Canine Longevity & Aging": "dogage",
    "Precision Canine Nutrition": "dogfood",
    "Canine Gestation & Whelping": "dogpregnancy",
    "Adult Weight & Size Scaling": "puppyweight",
    "Naming & Companion Identity": "dogname",
    "puppy-growth-plates": "doggrowth",
}

CALCULATOR_CATEGORIES = [
    ("dog-age", "Canine Longevity & Aging"),
    ("dog-food", "Precision Canine Nutrition"),
    ("dog-pregnancy", "Canine Gestation & Whelping"),
    ("puppy-weight", "Adult Weight & Size Scaling"),
    ("dog-name", "Naming & Companion Identity"),
    ("dog-growth", "puppy-growth-plates"),
]
CALCULATOR_CATALOG = [
    {
        "slug": "dogage",
        "name": "Dog Age Calculator",
        "short_name": "Dog Age",
        "category": "Canine Longevity & Aging",
        "summary": "Translate canine years into human biological equivalence using breed size and epigenetic scaling.",
        "features": ["Epigenetic logarithmic curve", "Size-adjusted aging rate", "Life-stage care notes"],
    },
    {
        "slug": "dogfood",
        "name": "Dog Food Calculator",
        "short_name": "Dog Food",
        "category": "Precision Canine Nutrition",
        "summary": "Calculate Resting Energy Requirement (RER), daily kcal target, kibble cups, and hydration needs.",
        "features": ["RER & MER veterinary formula", "Dry kibble & fresh food split", "Activity & neuter multiplier"],
    },
    {
        "slug": "dogpregnancy",
        "name": "Dog Pregnancy Calculator",
        "short_name": "Dog Pregnancy",
        "category": "Canine Gestation & Whelping",
        "summary": "Map the 63-day canine gestation calendar with ultrasound, X-ray, and whelping window dates.",
        "features": ["63-day whelping window", "Trimester milestone calendar", "Late-gestation calorie boost"],
    },
    {
        "slug": "puppyweight",
        "name": "Puppy Weight Predictor",
        "short_name": "Puppy Weight",
        "category": "Adult Weight & Size Scaling",
        "summary": "Project adult target weight from current puppy age in weeks, weight, and breed size curve.",
        "features": ["Adult weight range estimate", "12w / 24w / 52w checkpoints", "Metric & imperial output"],
    },
    {
        "slug": "dogname",
        "name": "Dog Name Generator",
        "short_name": "Name Generator",
        "category": "Naming & Companion Identity",
        "summary": "Discover curated dog names filtered by heritage, coat tone, personality, and two-syllable recall clarity.",
        "features": ["Recall-clarity filtering", "5 curated style collections", "Coat & temperament pairing"],
    },
    {
        "slug": "doggrowth",
        "name": "Dog Growth Tracker",
        "short_name": "Dog Growth",
        "category": "puppy-growth-plates",
        "summary": "Evaluate skeletal maturity progress, monthly weight velocity, and expected closure of growth plates.",
        "features": ["Maturity percentage meter", "Growth plate timeline", "Healthy pace check"],
    },
]

CALCULATOR_MAP = {item["slug"]: item for item in CALCULATOR_CATALOG}

def calculate_dog_age(years: float, months: int = 0, size: str = "medium") -> dict:
    """Compute human biological equivalent age using epigenetic & breed-size scaling."""
    total_years = max(0.1, float(years) + max(0, int(months)) / 12.0)

    size_factors = {
        "small": {"label": "Small (< 20 lbs)", "maturity_rate": 0.92, "senior_start": 10.0},
        "medium": {"label": "Medium (21–50 lbs)", "maturity_rate": 1.0, "senior_start": 8.0},
        "large": {"label": "Large (51–90 lbs)", "maturity_rate": 1.12, "senior_start": 7.0},
        "giant": {"label": "Giant (> 90 lbs)", "maturity_rate": 1.24, "senior_start": 5.5},
    }
    meta = size_factors.get(size, size_factors["medium"])

    if total_years <= 1.0:
        human_years = total_years * 15.0
    elif total_years <= 2.0:
        human_years = 15.0 + (total_years - 1.0) * 9.0
    else:
        # Blend UCSD epigenetic curve (16*ln(age) + 31) with size longevity factor
        epigenetic = 16.0 * math.log(total_years) + 31.0
        linear_adjusted = 24.0 + (total_years - 2.0) * (4.5 * meta["maturity_rate"])
        human_years = (epigenetic * 0.45) + (linear_adjusted * 0.55)

    if total_years < 1.0:
        stage = "Puppyhood"
        guidance = "Focus on gentle socialization, joint-safe play, and 3 daily meals."
    elif total_years < 2.2:
        stage = "Adolescence"
        guidance = "Reinforce recall consistency and transition gradually to adult maintenance calories."
    elif total_years < meta["senior_start"]:
        stage = "Prime Adulthood"
        guidance = "Maintain steady cardiovascular conditioning, dental hygiene, and annual wellness panels."
    else:
        stage = "Senior Years"
        guidance = "Prioritize omega-3 joint support, twice-yearly veterinary screenings, and low-impact walks."

    return {
        "dog_years_exact": round(total_years, 2),
        "human_years": round(human_years, 1),
        "size_label": meta["label"],
        "life_stage": stage,
        "guidance": guidance,
    }


