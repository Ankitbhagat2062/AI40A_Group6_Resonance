from flask import request, flash, redirect, url_for
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField
from wtforms.validators import DataRequired, Length, Regexp
from app.controllers.base_controller import BaseController
from app.models.quiz_result import ContactMessageModel
from app.services.calculators import CALCULATOR_CATALOG


class ContactForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    email = StringField("Email Address", validators=[DataRequired(), Regexp(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", message="Enter a valid email address."), Length(max=190)])
    subject = StringField("Subject", validators=[DataRequired(), Length(min=3, max=180)])
    message = TextAreaField("Message", validators=[DataRequired(), Length(min=10, max=2000)])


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

    @classmethod
    def contact(cls):
        form = ContactForm()
        contact_faqs = [
            {
                "q": "How quickly does the Resonance team respond to inquiries?",
                "a": "Editorial and technical inquiries are reviewed within one to two business days.",
            },
            {
                "q": "Can I suggest a new dog breed or calculator metric?",
                "a": "Yes—use the contact form to propose breed profiles, feeding parameters, or veterinary topic requests.",
            },
        ]
        if request.method == "POST":
            if form.validate_on_submit():
                ContactMessageModel.create(
                    name=form.name.data,
                    email=form.email.data,
                    subject=form.subject.data,
                    message=form.message.data,
                )
                flash("Your message has been received. Thank you for reaching out to Resonance.", "success")
                return redirect(url_for("public.contact"))
            flash("Please correct the highlighted fields before sending.", "error")

        return cls.render("contact.html", form=form, page_faqs=contact_faqs, active_nav="contact")

    @classmethod
    def privacy(cls):
        privacy_faqs = [
            {
                "q": "How does Resonance protect my email and dog profile data?",
                "a": "Passwords are salted and hashed server-side, sensitive quiz report email recipients are encrypted with Fernet cryptography, and every SQL query is strictly parameterized.",
            },
            {
                "q": "Can I delete my stored data at any time?",
                "a": "Yes. Inside your Profile dashboard you can delete individual dog records, clear activity logs, or permanently delete your account.",
            },
        ]
        return cls.render("privacy.html", page_faqs=privacy_faqs, active_nav="privacy")

    @classmethod
    def terms(cls):
        terms_faqs = [
            {
                "q": "Does Resonance replace veterinary medical diagnosis?",
                "a": "No. Resonance provides educational estimates for nutrition, age, growth, and gestation. Always consult a licensed veterinarian for clinical diagnosis or emergencies.",
            },
            {
                "q": "Can I restart the breed quiz or modify my saved results?",
                "a": "Yes. Signed-in members may restart the breed matching quiz at any time and update their profile records freely.",
            },
        ]
        return cls.render("terms.html", page_faqs=terms_faqs, active_nav="terms")