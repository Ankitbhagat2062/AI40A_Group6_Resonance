from flask import request, flash, redirect, url_for
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField
from wtforms.validators import DataRequired, Length, Regexp
from app.controllers.base_controller import BaseController
from app.models.quiz_result import ContactMessageModel
from app.services.calculators import CALCULATOR_CATALOG


class PublicController(BaseController):
    """Handles the 5 publicly accessible pages: Home, About, Contact, Privacy, Terms."""

    @classmethod
    def home(cls):
        home_faqs = [
            {
                "q": "What can I measure inside Resonance?",
                "a": "Resonance includes six dedicated tools: Dog Age, Dog Food & Calories, Dog Growth Trajectory, Puppy Adult Weight Predictor, Dog Pregnancy Calendar, and a recall-clarity Dog Name Generator.",
            },
            {
                "q": "Who is the Breed Matching Quiz built for?",
                "a": "Prospective or returning dog owners who want an honest match across apartment vs. yard space, daily exercise time, grooming effort, and family life.",
            },
            {
                "q": "Are Resonance's formulas safe for veterinary planning?",
                "a": "Our tools follow standard veterinary formulas (such as RER = 70 × kg^0.75 and 63-day canine gestation) for educational planning alongside your veterinarian.",
            },
        ]
        return cls.render(
            "home.html",
            calculators=CALCULATOR_CATALOG,
            page_faqs=home_faqs,
            active_nav="home",
        )

    @classmethod
    def about(cls):
        about_faqs = [
            {
                "q": "How was Resonance designed?",
                "a": "Resonance combines veterinary nutrition equations, canine developmental biology, and calm editorial care guides into one focused companion workspace.",
            },
            {
                "q": "Is Resonance free to use?",
                "a": "Yes. Creating an account unlocks all six calculators, the breed matching quiz with full report delivery, the care journal, and your companion profile.",
            },
        ]
        return cls.render("about.html", page_faqs=about_faqs, active_nav="about")
