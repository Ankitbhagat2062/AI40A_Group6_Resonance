BLOG_ARTICLES = [
    {
        "id": "canine-longevity-epigenetics",
        "title": "Beyond the 7-Year Myth: How Canine Longevity Actually Scales",
        "subtitle": "Understanding epigenetic aging, breed-size curves, and why the first 24 months move fastest.",
        "category": "Longevity Science",
        "author": "Dr. Hannah Lindqvist, DVM",
        "published": "November 2026",
        "read_time": "6 min read",
        "image": "/static/images/blog_senior.jpg",
        "image_alt": "Silver-muzzled senior Labrador resting peacefully on an oak floor",
        "excerpt": "Modern DNA methylation research reveals that dogs mature rapidly in their first two years before settling into a gentler curve shaped strongly by adult body weight.",
        "pull_quote": "A one-year-old dog is biologically closer to a young adult in their late twenties than to a seven-year-old child.",
        "sections": [
            {
                "heading": "Why the 1:7 Rule Breaks Down",
                "body": "For decades, households multiplied a dog's calendar age by seven. While convenient, that linear shortcut fails at both ends of life: puppies reach full sexual and skeletal maturity around 12 to 18 months, while giant breeds age noticeably faster after age five than toy breeds.",
            },
            {
                "heading": "The Logarithmic Epigenetic Curve",
                "body": "Researchers comparing canine and human DNA methylation clocks discovered a logarithmic relationship. The first calendar year corresponds roughly to 15–31 human biological years depending on developmental markers, after which physiological aging decelerates.",
            },
            {
                "heading": "Translating Age Into Practical Care",
                "body": "Knowing your dog's true physiological stage helps time orthopedic screenings, dental cleanings, and caloric reductions before stiffness or excess weight becomes entrenched.",
            },
        ],
        "faqs": [
            {
                "q": "At what age does a large-breed dog become a senior?",
                "a": "Large and giant breeds (over 55 lbs) typically enter their senior life stage between ages 5.5 and 7, whereas small breeds often remain in prime adulthood until age 9 or 10.",
            },
            {
                "q": "Can nutrition influence biological aging speed?",
                "a": "Yes. Landmark lifelong feeding studies show that keeping dogs at an ideal lean body condition extends median healthy lifespan by nearly two years.",
            },
        ],
    },
    {
        "id": "precision-fresh-nutrition",
        "title": "Caloric Density & Fresh Rations for Working and Companion Dogs",
        "subtitle": "How to calculate Resting Energy Requirement accurately and avoid silent overfeeding.",
        "category": "Canine Nutrition",
        "author": "Marcus Okafor, Canine Nutritionist",
        "published": "November 2026",
        "read_time": "5 min read",
        "image": "/static/images/blog_nutrition.jpg",
        "image_alt": "Balanced stoneware dog bowl with salmon, steamed pumpkin, blueberries, and greens",
        "excerpt": "Bag feeding charts routinely overestimate calories for neutered indoor companions by 20% or more. Measuring by metabolic body weight solves guesswork.",
        "pull_quote": "Metabolic energy scales to body weight raised to the 0.75 power—never linearly pound for pound.",
        "sections": [
            {
                "heading": "Start With Resting Energy Requirement",
                "body": "Every nutrition plan begins with RER: 70 multiplied by weight in kilograms to the 0.75 power. That baseline reflects the energy needed strictly for breathing, circulation, and cellular repair at rest.",
            },
            {
                "heading": "Choosing the Right Life-Stage Multiplier",
                "body": "A neutered adult companion walking 45 minutes daily typically requires 1.5× to 1.6× RER, while intact working dogs or rapidly growing puppies under four months require 2.0× to 3.0× RER.",
            },
            {
                "heading": "Hydration and Bowl Weighing",
                "body": "Scoop volume varies widely across kibble shapes. Weighing portions in grams—or combining measured dry kibble with lightly cooked protein and fiber—keeps daily intake consistent.",
            },
        ],
        "faqs": [
            {
                "q": "Why do small dogs need more calories per pound than large dogs?",
                "a": "Small breeds have a higher surface-area-to-volume ratio and faster heat loss, so their basal metabolic rate per pound is significantly higher.",
            },
            {
                "q": "How much daily water should my dog drink?",
                "a": "A healthy baseline is roughly 50–60 ml of water per kilogram of body weight daily, adjusted upward during warm weather or dry kibble feeding.",
            },
        ],
    },
    {
        "id": "senior-mobility-care",
        "title": "Quiet Strength: Nutritional and Joint Stewardship for Senior Dogs",
        "subtitle": "Early stiffness signals, low-impact conditioning, and preserving lean muscle mass after age seven.",
        "category": "Senior Wellness",
        "author": "Dr. Hannah Lindqvist, DVM",
        "published": "October 2026",
        "read_time": "4 min read",
        "image": "/static/images/hero.jpg",
        "image_alt": "Golden Retriever and Whippet resting calmly on natural linen in sunlit room",
        "excerpt": "Aging dogs do not need less protein—in fact, preserving lean muscle around aging joints demands highly digestible amino acids and consistent gentle motion.",
        "pull_quote": "Consistent ten-minute walks three times a day preserve mobility far better than a single exhausting weekend hike.",
        "sections": [
            {
                "heading": "Protein Quality Over Calorie Reduction",
                "body": "While senior dogs burn slightly fewer calories overall, cutting protein too sharply accelerates sarcopenia (muscle loss). Keep protein density high while trimming empty starch calories.",
            },
            {
                "heading": "Adapting Home Surfaces",
                "body": "Adding woven runners over slick hardwood floors and gentle ramps into vehicles prevents micro-slips that strain older hips and shoulders.",
            },
        ],
        "faqs": [
            {
                "q": "How often should senior dogs see a veterinarian?",
                "a": "Twice-yearly wellness exams with baseline bloodwork catch subtle kidney, thyroid, and dental shifts early.",
            },
            {
                "q": "Is cold weather harder on senior joints?",
                "a": "Yes. Warm sleeping pads away from drafts and brief warm-up walks ease morning stiffness.",
            },
        ],
    },
]

BLOG_MAP = {a["id"]: a for a in BLOG_ARTICLES}
from app.models.blog_article import BlogArticleModel
def get_all_blog_articles() -> list[dict]:
    db_articles = BlogArticleModel.list_all_dicts()
    existing_ids = {a["id"] for a in db_articles}
    manual = [a for a in BLOG_ARTICLES if a["id"] not in existing_ids]
    return db_articles + manual


def get_blog_map() -> dict[str, dict]:
    return {a["id"]: a for a in get_all_blog_articles()}