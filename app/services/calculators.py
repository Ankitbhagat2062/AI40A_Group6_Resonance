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

def calculate_dog_food(
    weight_lbs: float,
    life_stage: str = "adult_neutered",
    activity_level: str = "moderate",
    kcal_per_cup: float = 380.0,
) -> dict:
    """Compute RER, daily MER calories, dry kibble cups/grams, fresh ration grams, and water ml."""
    weight_lbs = max(2.0, float(weight_lbs))
    weight_kg = weight_lbs * 0.45359237
    rer = 70.0 * (weight_kg ** 0.75)

    stage_factors = {
        "puppy_young": ("Puppy (< 4 months)", 3.0),
        "puppy_older": ("Puppy (4–12 months)", 2.0),
        "adult_neutered": ("Adult (Neutered / Spayed)", 1.6),
        "adult_intact": ("Adult (Intact)", 1.8),
        "weight_loss": ("Weight Management", 1.15),
        "senior": ("Senior (7+ years)", 1.35),
        "working": ("Active Working / Sporting", 2.4),
    }
    activity_multipliers = {
        "low": ("Low (< 30 min walk)", 0.9),
        "moderate": ("Moderate (45–60 min daily)", 1.0),
        "high": ("High (90+ min active play)", 1.18),
    }

    stage_label, stage_mult = stage_factors.get(life_stage, stage_factors["adult_neutered"])
    act_label, act_mult = activity_multipliers.get(activity_level, activity_multipliers["moderate"])

    daily_kcal = rer * stage_mult * act_mult
    kcal_per_cup = max(200.0, float(kcal_per_cup))
    cups_per_day = daily_kcal / kcal_per_cup
    kibble_grams = cups_per_day * 105.0
    fresh_grams = daily_kcal / 1.45  # typical fresh cooked diet ~1.45 kcal/g
    water_ml = weight_kg * 55.0

    return {
        "weight_kg": round(weight_kg, 1),
        "rer_kcal": round(rer),
        "daily_kcal": round(daily_kcal),
        "cups_per_day": round(cups_per_day, 2),
        "kibble_grams": round(kibble_grams),
        "fresh_grams": round(fresh_grams),
        "water_ml": round(water_ml),
        "stage_label": stage_label,
        "activity_label": act_label,
        "meals_per_day": 3 if "puppy" in life_stage else 2,
    }

def calculate_dog_growth(age_weeks: int, current_weight_lbs: float, size_class: str = "medium") -> dict:
    """Estimate current skeletal maturity percentage, adult target weight, and growth plate closure."""
    age_weeks = max(4, min(104, int(age_weeks)))
    current_weight_lbs = max(1.0, float(current_weight_lbs))

    maturity_weeks = {
        "toy": ("Toy (< 12 lbs)", 36, 9.0),
        "small": ("Small (12–25 lbs)", 42, 18.0),
        "medium": ("Medium (26–55 lbs)", 52, 42.0),
        "large": ("Large (56–90 lbs)", 68, 72.0),
        "giant": ("Giant (90+ lbs)", 84, 115.0),
    }
    label, full_weeks, _ = maturity_weeks.get(size_class, maturity_weeks["medium"])

    # Logistic growth progress curve scaled to breed size maturity age
    progress = 1.0 / (1.0 + math.exp(-0.11 * (age_weeks - full_weeks * 0.42)))
    if age_weeks >= full_weeks:
        progress = 1.0
    progress = max(0.08, min(1.0, progress))

    projected_adult = current_weight_lbs / progress
    remaining_lbs = max(0.0, projected_adult - current_weight_lbs)
    growth_plates_weeks = int(full_weeks * 0.92)
    weeks_to_closure = max(0, growth_plates_weeks - age_weeks)

    if progress < 0.45:
        phase = "Rapid Skeletal Expansion"
    elif progress < 0.80:
        phase = "Lean Muscle & Frame Fill"
    elif progress < 0.98:
        phase = "Late Maturation"
    else:
        phase = "Skeletally Mature"

    return {
        "size_label": label,
        "maturity_percent": round(progress * 100, 1),
        "projected_adult_lbs": round(projected_adult, 1),
        "projected_adult_kg": round(projected_adult * 0.453592, 1),
        "remaining_lbs": round(remaining_lbs, 1),
        "growth_plate_closure_weeks": growth_plates_weeks,
        "weeks_to_closure": weeks_to_closure,
        "phase": phase,
    }

def calculate_puppy_weight(age_weeks: int, current_weight_lbs: float, size_class: str = "medium") -> dict:
    """Predict adult weight range with 12w, 24w, and 52w weight checkpoints."""
    growth = calculate_dog_growth(age_weeks, current_weight_lbs, size_class)
    est = growth["projected_adult_lbs"]
    low = round(est * 0.92, 1)
    high = round(est * 1.08, 1)

    checkpoints = []
    for wk in (12, 24, 36, 52):
        # Compute fraction at checkpoint week
        full_weeks = {"toy": 36, "small": 42, "medium": 52, "large": 68, "giant": 84}.get(size_class, 52)
        frac = 1.0 / (1.0 + math.exp(-0.11 * (wk - full_weeks * 0.42)))
        if wk >= full_weeks:
            frac = 1.0
        checkpoints.append({
            "week": wk,
            "weight_lbs": round(est * frac, 1),
            "weight_kg": round(est * frac * 0.453592, 1),
            "percent": round(frac * 100),
        })

    return {
        "estimated_lbs": est,
        "estimated_kg": round(est * 0.453592, 1),
        "range_low_lbs": low,
        "range_high_lbs": high,
        "maturity_percent": growth["maturity_percent"],
        "size_label": growth["size_label"],
        "checkpoints": checkpoints,
    }

def calculate_dog_pregnancy(breeding_date_str: str) -> dict:
    """Calculate 63-day canine gestation schedule and trimester milestones."""
    try:
        breeding_date = datetime.strptime(breeding_date_str.strip(), "%Y-%m-%d").date()
    except Exception:
        breeding_date = datetime.utcnow().date() - timedelta(days=21)

    today = datetime.utcnow().date()
    gestation_day = (today - breeding_date).days
    due_date = breeding_date + timedelta(days=63)
    window_start = breeding_date + timedelta(days=58)
    window_end = breeding_date + timedelta(days=65)

    if gestation_day < 0:
        trimester = "Pre-Breeding"
    elif gestation_day <= 21:
        trimester = "First Trimester (Days 1–21)"
    elif gestation_day <= 42:
        trimester = "Second Trimester (Days 22–42)"
    elif gestation_day <= 65:
        trimester = "Third Trimester (Days 43–63)"
    else:
        trimester = "Post-Whelping Window"

    milestones = [
        {"day": 14, "date": (breeding_date + timedelta(days=14)).strftime("%b %d, %Y"), "title": "Embryo Implantation", "note": "Keep exercise gentle and avoid sudden dietary shifts."},
        {"day": 28, "date": (breeding_date + timedelta(days=28)).strftime("%b %d, %Y"), "title": "Veterinary Ultrasound", "note": "Earliest reliable scan to confirm fetal heartbeats."},
        {"day": 42, "date": (breeding_date + timedelta(days=42)).strftime("%b %d, %Y"), "title": "Calorie Increase (+25%)", "note": "Transition gradually toward high-protein puppy/gestation rations."},
        {"day": 55, "date": (breeding_date + timedelta(days=55)).strftime("%b %d, %Y"), "title": "Radiograph Puppy Count", "note": "Veterinary X-ray reveals mineralized skeletons for safe delivery planning."},
        {"day": 61, "date": (breeding_date + timedelta(days=61)).strftime("%b %d, %Y"), "title": "Whelping Box & Temp Checks", "note": "A rectal temperature drop below 99°F typically signals labor within 24 hours."},
        {"day": 63, "date": due_date.strftime("%b %d, %Y"), "title": "Expected Whelping Date", "note": "Normal canine delivery window spans days 58 to 65."},
    ]

    progress_pct = max(0, min(100, round((gestation_day / 63.0) * 100)))

    return {
        "breeding_date": breeding_date.strftime("%b %d, %Y"),
        "breeding_iso": breeding_date.strftime("%Y-%m-%d"),
        "due_date": due_date.strftime("%b %d, %Y"),
        "window_start": window_start.strftime("%b %d"),
        "window_end": window_end.strftime("%b %d, %Y"),
        "gestation_day": gestation_day,
        "days_remaining": max(0, 63 - gestation_day),
        "progress_pct": progress_pct,
        "trimester": trimester,
        "calorie_multiplier": "1.35× maintenance" if gestation_day >= 42 else "1.0× maintenance",
        "milestones": milestones,
    }


def calculate_dog_food(
    weight_lbs: float,
    life_stage: str = "adult_neutered",
    activity_level: str = "moderate",
    kcal_per_cup: float = 380.0,
) -> dict:
    """Compute RER, daily MER calories, dry kibble cups/grams, fresh ration grams, and water ml."""
    weight_lbs = max(2.0, float(weight_lbs))
    weight_kg = weight_lbs * 0.45359237
    rer = 70.0 * (weight_kg ** 0.75)

    stage_factors = {
        "puppy_young": ("Puppy (< 4 months)", 3.0),
        "puppy_older": ("Puppy (4–12 months)", 2.0),
        "adult_neutered": ("Adult (Neutered / Spayed)", 1.6),
        "adult_intact": ("Adult (Intact)", 1.8),
        "weight_loss": ("Weight Management", 1.15),
        "senior": ("Senior (7+ years)", 1.35),
        "working": ("Active Working / Sporting", 2.4),
    }
    activity_multipliers = {
        "low": ("Low (< 30 min walk)", 0.9),
        "moderate": ("Moderate (45–60 min daily)", 1.0),
        "high": ("High (90+ min active play)", 1.18),
    }

    stage_label, stage_mult = stage_factors.get(life_stage, stage_factors["adult_neutered"])
    act_label, act_mult = activity_multipliers.get(activity_level, activity_multipliers["moderate"])

    daily_kcal = rer * stage_mult * act_mult
    kcal_per_cup = max(200.0, float(kcal_per_cup))
    cups_per_day = daily_kcal / kcal_per_cup
    kibble_grams = cups_per_day * 105.0
    fresh_grams = daily_kcal / 1.45  # typical fresh cooked diet ~1.45 kcal/g
    water_ml = weight_kg * 55.0

    return {
        "weight_kg": round(weight_kg, 1),
        "rer_kcal": round(rer),
        "daily_kcal": round(daily_kcal),
        "cups_per_day": round(cups_per_day, 2),
        "kibble_grams": round(kibble_grams),
        "fresh_grams": round(fresh_grams),
        "water_ml": round(water_ml),
        "stage_label": stage_label,
        "activity_label": act_label,
        "meals_per_day": 3 if "puppy" in life_stage else 2,
    }


def calculate_dog_growth(age_weeks: int, current_weight_lbs: float, size_class: str = "medium") -> dict:
    """Estimate current skeletal maturity percentage, adult target weight, and growth plate closure."""
    age_weeks = max(4, min(104, int(age_weeks)))
    current_weight_lbs = max(1.0, float(current_weight_lbs))

    maturity_weeks = {
        "toy": ("Toy (< 12 lbs)", 36, 9.0),
        "small": ("Small (12–25 lbs)", 42, 18.0),
        "medium": ("Medium (26–55 lbs)", 52, 42.0),
        "large": ("Large (56–90 lbs)", 68, 72.0),
        "giant": ("Giant (90+ lbs)", 84, 115.0),
    }
    label, full_weeks, _ = maturity_weeks.get(size_class, maturity_weeks["medium"])

    # Logistic growth progress curve scaled to breed size maturity age
    progress = 1.0 / (1.0 + math.exp(-0.11 * (age_weeks - full_weeks * 0.42)))
    if age_weeks >= full_weeks:
        progress = 1.0
    progress = max(0.08, min(1.0, progress))

    projected_adult = current_weight_lbs / progress
    remaining_lbs = max(0.0, projected_adult - current_weight_lbs)
    growth_plates_weeks = int(full_weeks * 0.92)
    weeks_to_closure = max(0, growth_plates_weeks - age_weeks)

    if progress < 0.45:
        phase = "Rapid Skeletal Expansion"
    elif progress < 0.80:
        phase = "Lean Muscle & Frame Fill"
    elif progress < 0.98:
        phase = "Late Maturation"
    else:
        phase = "Skeletally Mature"

    return {
        "size_label": label,
        "maturity_percent": round(progress * 100, 1),
        "projected_adult_lbs": round(projected_adult, 1),
        "projected_adult_kg": round(projected_adult * 0.453592, 1),
        "remaining_lbs": round(remaining_lbs, 1),
        "growth_plate_closure_weeks": growth_plates_weeks,
        "weeks_to_closure": weeks_to_closure,
        "phase": phase,
    }


def calculate_puppy_weight(age_weeks: int, current_weight_lbs: float, size_class: str = "medium") -> dict:
    """Predict adult weight range with 12w, 24w, and 52w weight checkpoints."""
    growth = calculate_dog_growth(age_weeks, current_weight_lbs, size_class)
    est = growth["projected_adult_lbs"]
    low = round(est * 0.92, 1)
    high = round(est * 1.08, 1)

    checkpoints = []
    for wk in (12, 24, 36, 52):
        # Compute fraction at checkpoint week
        full_weeks = {"toy": 36, "small": 42, "medium": 52, "large": 68, "giant": 84}.get(size_class, 52)
        frac = 1.0 / (1.0 + math.exp(-0.11 * (wk - full_weeks * 0.42)))
        if wk >= full_weeks:
            frac = 1.0
        checkpoints.append({
            "week": wk,
            "weight_lbs": round(est * frac, 1),
            "weight_kg": round(est * frac * 0.453592, 1),
            "percent": round(frac * 100),
        })

    return {
        "estimated_lbs": est,
        "estimated_kg": round(est * 0.453592, 1),
        "range_low_lbs": low,
        "range_high_lbs": high,
        "maturity_percent": growth["maturity_percent"],
        "size_label": growth["size_label"],
        "checkpoints": checkpoints,
    }


def calculate_dog_pregnancy(breeding_date_str: str) -> dict:
    """Calculate 63-day canine gestation schedule and trimester milestones."""
    try:
        breeding_date = datetime.strptime(breeding_date_str.strip(), "%Y-%m-%d").date()
    except Exception:
        breeding_date = datetime.utcnow().date() - timedelta(days=21)

    today = datetime.utcnow().date()
    gestation_day = (today - breeding_date).days
    due_date = breeding_date + timedelta(days=63)
    window_start = breeding_date + timedelta(days=58)
    window_end = breeding_date + timedelta(days=65)

    if gestation_day < 0:
        trimester = "Pre-Breeding"
    elif gestation_day <= 21:
        trimester = "First Trimester (Days 1–21)"
    elif gestation_day <= 42:
        trimester = "Second Trimester (Days 22–42)"
    elif gestation_day <= 65:
        trimester = "Third Trimester (Days 43–63)"
    else:
        trimester = "Post-Whelping Window"

    milestones = [
        {"day": 14, "date": (breeding_date + timedelta(days=14)).strftime("%b %d, %Y"), "title": "Embryo Implantation", "note": "Keep exercise gentle and avoid sudden dietary shifts."},
        {"day": 28, "date": (breeding_date + timedelta(days=28)).strftime("%b %d, %Y"), "title": "Veterinary Ultrasound", "note": "Earliest reliable scan to confirm fetal heartbeats."},
        {"day": 42, "date": (breeding_date + timedelta(days=42)).strftime("%b %d, %Y"), "title": "Calorie Increase (+25%)", "note": "Transition gradually toward high-protein puppy/gestation rations."},
        {"day": 55, "date": (breeding_date + timedelta(days=55)).strftime("%b %d, %Y"), "title": "Radiograph Puppy Count", "note": "Veterinary X-ray reveals mineralized skeletons for safe delivery planning."},
        {"day": 61, "date": (breeding_date + timedelta(days=61)).strftime("%b %d, %Y"), "title": "Whelping Box & Temp Checks", "note": "A rectal temperature drop below 99°F typically signals labor within 24 hours."},
        {"day": 63, "date": due_date.strftime("%b %d, %Y"), "title": "Expected Whelping Date", "note": "Normal canine delivery window spans days 58 to 65."},
    ]

    progress_pct = max(0, min(100, round((gestation_day / 63.0) * 100)))

    return {
        "breeding_date": breeding_date.strftime("%b %d, %Y"),
        "breeding_iso": breeding_date.strftime("%Y-%m-%d"),
        "due_date": due_date.strftime("%b %d, %Y"),
        "window_start": window_start.strftime("%b %d"),
        "window_end": window_end.strftime("%b %d, %Y"),
        "gestation_day": gestation_day,
        "days_remaining": max(0, 63 - gestation_day),
        "progress_pct": progress_pct,
        "trimester": trimester,
        "calorie_multiplier": "1.35× maintenance" if gestation_day >= 42 else "1.0× maintenance",
        "milestones": milestones,
    }


DOG_NAME_CATALOG = [
    {"name": "Alder", "style": "nature", "gender": "unisex", "meaning": "Grounded forest tree; crisp two-syllable recall."},
    {"name": "Bramble", "style": "nature", "gender": "unisex", "meaning": "Wild woodland thicket; warm and spirited."},
    {"name": "Juniper", "style": "nature", "gender": "female", "meaning": "Evergreen berry; bright, clean consonants."},
    {"name": "Rowan", "style": "nature", "gender": "unisex", "meaning": "Mountain ash tree; gentle yet athletic cadence."},
    {"name": "Cedar", "style": "nature", "gender": "male", "meaning": "Aromatic timber; steady and loyal presence."},
    {"name": "Maple", "style": "nature", "gender": "female", "meaning": "Warm amber autumn leaf; sweet everyday call."},
    {"name": "Otis", "style": "classic", "gender": "male", "meaning": "Timeless heritage favorite with sharp vocal snap."},
    {"name": "Clara", "style": "classic", "gender": "female", "meaning": "Clear and bright; effortless two-syllable training cue."},
    {"name": "Arthur", "style": "classic", "gender": "male", "meaning": "Noble and steady companion name."},
    {"name": "Mabel", "style": "classic", "gender": "female", "meaning": "Lovable vintage charm for affectionate breeds."},
    {"name": "Walter", "style": "classic", "gender": "male", "meaning": "Distinguished, dignified, and unmistakably warm."},
    {"name": "Nora", "style": "classic", "gender": "female", "meaning": "Short, luminous, and easy to hear outdoors."},
    {"name": "Atticus", "style": "literary", "gender": "male", "meaning": "Principled literary classic suited to wise hounds."},
    {"name": "Sylvie", "style": "literary", "gender": "female", "meaning": "Spirit of the woods; light and agile."},
    {"name": "Holden", "style": "literary", "gender": "male", "meaning": "Thoughtful modernist classic."},
    {"name": "Darcy", "style": "literary", "gender": "unisex", "meaning": "Crisp consonants with enduring literary poise."},
    {"name": "Wren", "style": "literary", "gender": "unisex", "meaning": "Small songbird; crisp single-syllable snap."},
    {"name": "Orwell", "style": "literary", "gender": "male", "meaning": "Sharp and distinctive for clever herding dogs."},
    {"name": "Mochi", "style": "playful", "gender": "unisex", "meaning": "Soft, joyful, and upbeat for bouncy pups."},
    {"name": "Biscuit", "style": "playful", "gender": "unisex", "meaning": "Warm golden kitchen classic."},
    {"name": "Pippin", "style": "playful", "gender": "male", "meaning": "Curious and nimble adventurer."},
    {"name": "Clover", "style": "playful", "gender": "female", "meaning": "Lucky meadow bloom; cheerful energy."},
    {"name": "Waffles", "style": "playful", "gender": "unisex", "meaning": "Endearing, friendly, and impossible to say sternly."},
    {"name": "Zuzu", "style": "playful", "gender": "female", "meaning": "High-contrast z-sounds ideal for rapid recall."},
    {"name": "Freya", "style": "nordic", "gender": "female", "meaning": "Nordic poise; tailored for northern and herding breeds."},
    {"name": "Soren", "style": "nordic", "gender": "male", "meaning": "Clean Scandinavian cadence; calm focus."},
    {"name": "Astrid", "style": "nordic", "gender": "female", "meaning": "Starlit clarity with strong consonants."},
    {"name": "Bram", "style": "nordic", "gender": "male", "meaning": "Brief, rugged, and reliable in open fields."},
    {"name": "Tove", "style": "nordic", "gender": "unisex", "meaning": "Nordic minimalist favorite; crisp and warm."},
    {"name": "Koda", "style": "nordic", "gender": "male", "meaning": "Friend and trail partner."},
]


def generate_dog_names(style: str = "all", gender: str = "all", coat: str = "any", count: int = 8) -> dict:
    """Return curated dog names matched to style and gender preferences."""
    pool = [
        item for item in DOG_NAME_CATALOG
        if (style == "all" or item["style"] == style)
        and (gender == "all" or item["gender"] in (gender, "unisex"))
    ]
    if not pool:
        pool = list(DOG_NAME_CATALOG)

    selected = pool[:count] if len(pool) <= count else random.sample(pool, count)
    coat_notes = {
        "golden": "Warm amber and sunlit tones pair naturally with Alder, Maple, and Biscuit.",
        "black": "High-contrast names with crisp initial consonants like Otis, Astrid, and Cedar stand out.",
        "white": "Nordic and botanical names such as Soren, Wren, and Clover complement light coats.",
        "merle": "Expressive literary or woodland names like Sylvie, Rowan, and Bramble fit mottled coats.",
        "any": "Two-syllable names ending in a vowel or soft consonant maximize outdoor recall.",
    }
    return {
        "names": selected,
        "style": style,
        "gender": gender,
        "coat_note": coat_notes.get(coat, coat_notes["any"]),
    }