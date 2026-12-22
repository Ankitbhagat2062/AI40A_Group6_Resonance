QUIZ_QUESTIONS = [
    {
        "id": "home_space",
        "title": "What best describes your home environment?",
        "subtitle": "Space shapes daily movement and how comfortably a breed settles indoors.",
        "options": [
            {"value": "apartment", "label": "Compact apartment or condo without a private yard"},
            {"value": "townhouse", "label": "Townhouse or modest home with shared/patio outdoor access"},
            {"value": "suburban_yard", "label": "Single-family house with a fenced yard"},
            {"value": "rural_acreage", "label": "Rural property, trails, or wide open acreage"},
        ],
    },
    {
        "id": "exercise_daily",
        "title": "How much active outdoor exercise can you provide daily?",
        "subtitle": "Include brisk walks, fetch, trail runs, and structured enrichment.",
        "options": [
            {"value": "light", "label": "20–30 minutes of gentle neighborhood walks"},
            {"value": "moderate", "label": "45–60 minutes of daily walking and play"},
            {"value": "active", "label": "60–90 minutes of brisk hiking or running"},
            {"value": "athlete", "label": "90+ minutes of intense sport, agility, or trail work"},
        ],
    },
    {
        "id": "experience",
        "title": "What is your dog handling and training experience?",
        "subtitle": "Some breeds thrive on subtle consistency, while others forgive beginner mistakes.",
        "options": [
            {"value": "first_time", "label": "First-time dog caregiver"},
            {"value": "some", "label": "Had a family dog growing up or some training experience"},
            {"value": "experienced", "label": "Confident with structured obedience and working drives"},
        ],
    },
    {
        "id": "size_pref",
        "title": "Which adult size fits your routine best?",
        "subtitle": "Consider lifting in emergencies, travel crates, and car space.",
        "options": [
            {"value": "small", "label": "Small (under 25 lbs)"},
            {"value": "medium", "label": "Medium (25–55 lbs)"},
            {"value": "large", "label": "Large (55–90 lbs)"},
            {"value": "flexible", "label": "Open to any size that fits my lifestyle"},
        ],
    },
    {
        "id": "grooming",
        "title": "How much coat brushing and shedding can you manage?",
        "subtitle": "Double coats shed seasonally; curly coats need scheduled trims.",
        "options": [
            {"value": "minimal", "label": "Minimal brushing and low shedding preferred"},
            {"value": "weekly", "label": "Weekly brushing and normal seasonal shedding is fine"},
            {"value": "dedicated", "label": "Happy to schedule regular salon grooming or daily brushing"},
        ],
    },
    {
        "id": "household",
        "title": "Who else shares your household?",
        "subtitle": "Temperament gentleness and herding instincts matter around kids and cats.",
        "options": [
            {"value": "solo_couple", "label": "Solo adult or quiet couple"},
            {"value": "young_kids", "label": "Active household with young children"},
            {"value": "multi_pet", "label": "Home with cats or other dogs"},
        ],
    },
    {
        "id": "climate",
        "title": "What climate will your dog spend most seasons in?",
        "subtitle": "Coat density and muzzle structure affect heat and cold tolerance.",
        "options": [
            {"value": "warm", "label": "Warm or humid most of the year"},
            {"value": "temperate", "label": "Four balanced seasons"},
            {"value": "cold", "label": "Cool, snowy, or brisk northern climate"},
        ],
    },
    {
        "id": "companionship",
        "title": "What personality dynamic resonates with you?",
        "subtitle": "Balance velcro-like affection against calm independence.",
        "options": [
            {"value": "velcro", "label": "Deeply affectionate, always by my side"},
            {"value": "playful_partner", "label": "Cheerful, eager-to-please training partner"},
            {"value": "calm_independent", "label": "Composed, quiet, and respectfully independent"},
        ],
    },
]


BREED_PROFILES = [
    {
        "name": "Golden Retriever",
        "size": "large",
        "energy": "active",
        "space": ["suburban_yard", "rural_acreage", "townhouse"],
        "experience": ["first_time", "some", "experienced"],
        "grooming": ["weekly", "dedicated"],
        "household": ["young_kids", "multi_pet", "solo_couple"],
        "climate": ["temperate", "cold"],
        "companionship": ["velcro", "playful_partner"],
        "lifespan": "10–12 years",
        "weight_range": "55–75 lbs",
        "summary": "Patient, deeply social, and forgiving for first-time families who enjoy daily outdoor walks.",
        "care_focus": "Maintain lean joint weight and brush their feathered double coat twice weekly.",
    },
    {
        "name": "Whippet",
        "size": "medium",
        "energy": "moderate",
        "space": ["apartment", "townhouse", "suburban_yard"],
        "experience": ["first_time", "some", "experienced"],
        "grooming": ["minimal", "weekly"],
        "household": ["solo_couple", "young_kids"],
        "climate": ["warm", "temperate"],
        "companionship": ["calm_independent", "velcro"],
        "lifespan": "12–15 years",
        "weight_range": "25–40 lbs",
        "summary": "Remarkably quiet indoors—an athletic sprinter outdoors who settles like a cat on the sofa.",
        "care_focus": "Provide a fenced sprint area and a light insulated coat in winter.",
    },
    {
        "name": "Cavalier King Charles Spaniel",
        "size": "small",
        "energy": "light",
        "space": ["apartment", "townhouse", "suburban_yard"],
        "experience": ["first_time", "some"],
        "grooming": ["weekly", "dedicated"],
        "household": ["solo_couple", "young_kids", "multi_pet"],
        "climate": ["temperate", "warm"],
        "companionship": ["velcro"],
        "lifespan": "12–15 years",
        "weight_range": "13–18 lbs",
        "summary": "Gentle, adaptable, and warmly attentive in apartments or multi-pet households.",
        "care_focus": "Keep ear feathers clean and schedule routine cardiac auscultations.",
    },
    {
        "name": "Australian Shepherd",
        "size": "medium",
        "energy": "athlete",
        "space": ["suburban_yard", "rural_acreage"],
        "experience": ["some", "experienced"],
        "grooming": ["weekly", "dedicated"],
        "household": ["solo_couple", "young_kids"],
        "climate": ["temperate", "cold"],
        "companionship": ["playful_partner", "velcro"],
        "lifespan": "12–15 years",
        "weight_range": "40–65 lbs",
        "summary": "Brilliant, agile, and deeply bonded to active owners who love trails, tricks, and structured work.",
        "care_focus": "Pair physical exercise with daily scent work or puzzle enrichment.",
    },
    {
        "name": "Miniature Poodle",
        "size": "small",
        "energy": "moderate",
        "space": ["apartment", "townhouse", "suburban_yard"],
        "experience": ["first_time", "some", "experienced"],
        "grooming": ["dedicated"],
        "household": ["solo_couple", "young_kids", "multi_pet"],
        "climate": ["warm", "temperate", "cold"],
        "companionship": ["playful_partner", "velcro"],
        "lifespan": "12–16 years",
        "weight_range": "12–18 lbs",
        "summary": "Low-shedding intellect with athletic agility and effortless apartment adaptability.",
        "care_focus": "Schedule clip-and-comb grooming every 5–6 weeks and teach playful brain games.",
    },
    {
        "name": "Labrador Retriever",
        "size": "large",
        "energy": "active",
        "space": ["suburban_yard", "rural_acreage", "townhouse"],
        "experience": ["first_time", "some", "experienced"],
        "grooming": ["minimal", "weekly"],
        "household": ["young_kids", "multi_pet", "solo_couple"],
        "climate": ["temperate", "cold"],
        "companionship": ["playful_partner", "velcro"],
        "lifespan": "11–13 years",
        "weight_range": "55–80 lbs",
        "summary": "Steady, cheerful, and food-motivated—an enduring match for family adventures and retrieval play.",
        "care_focus": "Measure kibble carefully to protect hips and keep lean body condition.",
    },
    {
        "name": "French Bulldog",
        "size": "small",
        "energy": "light",
        "space": ["apartment", "townhouse"],
        "experience": ["first_time", "some"],
        "grooming": ["minimal"],
        "household": ["solo_couple", "multi_pet"],
        "climate": ["temperate"],
        "companionship": ["velcro", "calm_independent"],
        "lifespan": "10–12 years",
        "weight_range": "18–28 lbs",
        "summary": "Compact, low-bark city companion with expressive personality and modest exercise demands.",
        "care_focus": "Avoid mid-day summer heat and keep facial skin folds clean and dry.",
    },
    {
        "name": "Vizsla",
        "size": "medium",
        "energy": "athlete",
        "space": ["suburban_yard", "rural_acreage", "townhouse"],
        "experience": ["some", "experienced"],
        "grooming": ["minimal"],
        "household": ["solo_couple", "young_kids"],
        "climate": ["warm", "temperate"],
        "companionship": ["velcro", "playful_partner"],
        "lifespan": "12–15 years",
        "weight_range": "44–60 lbs",
        "summary": "Sleek, wash-and-wear endurance runner that craves close daily partnership.",
        "care_focus": "Channel high stamina into trail running or scent games and keep them close indoors.",
    },
    {
        "name": "Basenji",
        "size": "small",
        "energy": "moderate",
        "space": ["apartment", "townhouse", "suburban_yard"],
        "experience": ["some", "experienced"],
        "grooming": ["minimal"],
        "household": ["solo_couple"],
        "climate": ["warm", "temperate"],
        "companionship": ["calm_independent"],
        "lifespan": "13–14 years",
        "weight_range": "20–24 lbs",
        "summary": "Fastidious, barkless, and self-possessed—ideal for quiet households wanting clean minimal grooming.",
        "care_focus": "Use secure leashes outdoors and provide high-value positive reinforcement.",
    },
    {
        "name": "Bernese Mountain Dog",
        "size": "large",
        "energy": "moderate",
        "space": ["suburban_yard", "rural_acreage"],
        "experience": ["first_time", "some", "experienced"],
        "grooming": ["weekly", "dedicated"],
        "household": ["young_kids", "multi_pet"],
        "climate": ["cold", "temperate"],
        "companionship": ["velcro", "calm_independent"],
        "lifespan": "7–10 years",
        "weight_range": "70–110 lbs",
        "summary": "Calm, affectionate gentle giant suited for cool climates and grounded family routines.",
        "care_focus": "Protect developing puppy joints from repetitive jumping and brush weekly.",
    },
    {
        "name": "Bichon Frise",
        "size": "small",
        "energy": "light",
        "space": ["apartment", "townhouse", "suburban_yard"],
        "experience": ["first_time", "some"],
        "grooming": ["dedicated"],
        "household": ["young_kids", "multi_pet", "solo_couple"],
        "climate": ["warm", "temperate"],
        "companionship": ["playful_partner", "velcro"],
        "lifespan": "14–15 years",
        "weight_range": "12–18 lbs",
        "summary": "Upbeat, nearly non-shedding companion that thrives on indoor games and gentle strolls.",
        "care_focus": "Brush plush curls every few days to prevent matting.",
    },
    {
        "name": "Border Collie",
        "size": "medium",
        "energy": "athlete",
        "space": ["suburban_yard", "rural_acreage"],
        "experience": ["experienced"],
        "grooming": ["weekly"],
        "household": ["solo_couple"],
        "climate": ["temperate", "cold"],
        "companionship": ["playful_partner"],
        "lifespan": "12–15 years",
        "weight_range": "30–50 lbs",
        "summary": "Unmatched problem-solver built for experienced handlers pursuing agility, hiking, or herding sports.",
        "care_focus": "Structure daily mental work so high focus stays constructive.",
    },
]


def evaluate_breed_quiz(answers: dict) -> dict:
    """Score all breeds deterministically against user answers and return top 3 with explanations."""
    scored = []
    energy_order = ["light", "moderate", "active", "athlete"]

    for breed in BREED_PROFILES:
        score = 50
        reasons = []

        # Living space
        home = answers.get("home_space", "townhouse")
        if home in breed["space"]:
            score += 13
            reasons.append("well suited to your living space")
        else:
            score -= 6

        # Daily exercise alignment
        user_e = answers.get("exercise_daily", "moderate")
        if user_e == breed["energy"]:
            score += 16
            reasons.append("matches your daily exercise cadence")
        elif abs(energy_order.index(user_e) - energy_order.index(breed["energy"])) == 1:
            score += 8
            reasons.append("aligns closely with your activity schedule")
        else:
            score -= 8

        # Experience
        exp = answers.get("experience", "some")
        if exp in breed["experience"]:
            score += 9
            reasons.append("fits your handling comfort level")
        else:
            score -= 7

        # Size preference
        size_pref = answers.get("size_pref", "flexible")
        if size_pref == "flexible" or size_pref == breed["size"]:
            score += 10
            if size_pref != "flexible":
                reasons.append(f"right in your preferred {size_pref} weight bracket")

        # Grooming
        groom = answers.get("grooming", "weekly")
        if groom in breed["grooming"]:
            score += 8
            reasons.append("fits your grooming & shedding tolerance")

        # Household
        hh = answers.get("household", "solo_couple")
        if hh in breed["household"]:
            score += 9
            reasons.append("harmonizes with your household members")

        # Climate
        clim = answers.get("climate", "temperate")
        if clim in breed["climate"]:
            score += 6

        # Companionship dynamic
        comp = answers.get("companionship", "playful_partner")
        if comp in breed["companionship"]:
            score += 9
            reasons.append("shares your ideal companionship dynamic")

        clamped_score = max(62, min(98, score))
        reason_text = (
            f"{breed['name']} scored {clamped_score}% because it is " + ", ".join(reasons[:3]) + "."
            if reasons
            else f"{breed['name']} offers a balanced temperament profile for your routine."
        )

        scored.append({
            "name": breed["name"],
            "score": clamped_score,
            "size": breed["size"].title(),
            "energy": breed["energy"].title(),
            "lifespan": breed["lifespan"],
            "weight_range": breed["weight_range"],
            "summary": breed["summary"],
            "care_focus": breed["care_focus"],
            "reason": reason_text,
        })

    scored.sort(key=lambda b: (-b["score"], b["name"]))
    top_3 = scored[:3]

    top_breed = top_3[0]
    report_summary = (
        f"Based on your {answers.get('home_space', 'home').replace('_', ' ')} setting, "
        f"{answers.get('exercise_daily', 'moderate')} daily exercise plan, and "
        f"{answers.get('companionship', 'balanced').replace('_', ' ')} companionship style, "
        f"{top_breed['name']} leads your profile at {top_breed['score']}% compatibility."
    )

    return {
        "top_3": top_3,
        "report_summary": report_summary,
        "answers": answers,
    }