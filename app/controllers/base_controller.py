from urllib.parse import urlparse
from flask import g, render_template
from app.models.activity import ActivityModel


GLOBAL_FAQS = [
    {
        "q": "How accurate are Resonance's canine calculators compared to standard 7-year rules?",
        "a": "Resonance replaces flat multipliers with size-adjusted epigenetic age curves, metabolic body weight (BW^0.75) nutrition math, and logistic skeletal maturity curves.",
    },
    {
        "q": "Why do I need a free account to use the calculators, quiz, and blog?",
        "a": "Signing in lets Resonance save your dog's measurements, track which calculators and articles help you most, and email or archive your personalized breed report.",
    },
    {
        "q": "Can I save multiple dogs and update their weights over time?",
        "a": "Yes. Your Profile dashboard lets you add, edit, and delete companion dog records as your puppy grows or your household routine changes.",
    },
    {
        "q": "How does the Breed Matching Quiz decide my top three breeds?",
        "a": "Our 8-dimension scoring engine weights living space, daily exercise hours, handling experience, grooming tolerance, household composition, climate, size, and companionship style.",
    },
]


class BaseController:
    """Shared controller helpers for rendering templates with global context."""

    @staticmethod
    def safe_redirect_target(target: str | None, default: str = "/profile") -> str:
        if not target:
            return default
        parsed = urlparse(target)
        if parsed.scheme or parsed.netloc:
            return default
        if not target.startswith("/"):
            return default
        return target

    @staticmethod
    def render(template_name: str, **context):
        context.setdefault("current_user", getattr(g, "current_user", None))
        context.setdefault("most_used_calculators", ActivityModel.top_calculators_global(4))
        context.setdefault("top_blog_articles", ActivityModel.top_blogs_global(3))
        context.setdefault("page_faqs", GLOBAL_FAQS)
        return render_template(template_name, **context)