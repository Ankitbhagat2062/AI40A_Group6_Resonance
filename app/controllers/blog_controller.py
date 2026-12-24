import random
from flask import g, abort
from app.controllers.base_controller import BaseController
from app.models.activity import ActivityModel
from app.services.calculators import CALCULATOR_CATALOG , CATEGORY_TO_CALC_SLUG
from app.services.blog_data import get_all_blog_articles, get_blog_map

class BlogController(BaseController):
    """Protected controller for /blog index and /blog/<articleid> detail pages."""
    @classmethod
    def index(cls):
        all_articles = get_all_blog_articles()
        featured = all_articles[0]
        random_calculators = random.sample(CALCULATOR_CATALOG, k=min(3, len(CALCULATOR_CATALOG)))
        blog_faqs = [
            {
                "q": "Who authors the Resonance Care Journal?",
                "a": "Articles are curated around veterinary nutrition, canine orthopedic development, and longevity research.",
            },
            {
                "q": "Do my most-read articles appear in my profile?",
                "a": "Yes. Reading any article logs your interest so your Profile tracks your top reading topics.",
            },
        ]
        return cls.render(
            "blog/index.html",
            featured_article=featured,
            articles=all_articles,
            random_calculators=random_calculators,
            page_faqs=blog_faqs,
            active_nav="blog",
        )

    @classmethod
    def article(cls, article_id: str):
        blog_map = get_blog_map()
        all_articles = get_all_blog_articles()
        article = blog_map.get(article_id)
        if not article:
            abort(404)
        ActivityModel.record(g.current_user["id"], "blog", article["id"], article["title"])
        related_articles = [a for a in all_articles if a["id"] != article["id"]][:2]
        article_category = (article.get("category") or "").strip()
        matched_slug = CATEGORY_TO_CALC_SLUG.get(article_category)
        matched_calcs = [
            c for c in CALCULATOR_CATALOG
            if c["category"] == article_category or c["slug"] == matched_slug
        ]
        other_calcs = [c for c in CALCULATOR_CATALOG if c not in matched_calcs]
        random.shuffle(other_calcs)

        limit = min(3, len(CALCULATOR_CATALOG))
        random_calculators = (matched_calcs + other_calcs)[:limit]
        return cls.render(
            "blog/article.html",
            article=article,
            related_articles=related_articles,
            random_calculators=random_calculators,
            page_faqs=article["faqs"],
            active_nav="blog",
        )