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
