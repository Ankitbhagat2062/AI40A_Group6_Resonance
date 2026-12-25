from flask import request, g, redirect, url_for, flash
from flask_wtf import FlaskForm
from wtforms import StringField
from wtforms.validators import DataRequired, Length, Regexp
from app.controllers.base_controller import BaseController
from app.models.quiz_result import QuizResultModel
from app.models.activity import ActivityModel
from app.services.quiz_engine import QUIZ_QUESTIONS, evaluate_breed_quiz
from app.services.email_service import send_quiz_report_email, build_quiz_report_text


class QuizReportEmailForm(FlaskForm):
    recipient_name = StringField("Your Name", validators=[DataRequired(), Length(min=2, max=120)])
    recipient_email = StringField("Email Address", validators=[DataRequired(), Regexp(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", message="Enter a valid email address."), Length(max=190)])


class QuizController(BaseController):
    """Protected controller for Breed Matching Quiz (/quiz, /quiz/start, /quiz/result)."""

    @classmethod
    def home(cls):
        user = g.current_user
        existing = QuizResultModel.latest_for_user(user["id"])
        quiz_faqs = [
            {
                "q": "How does the Resonance Breed Matching Engine work?",
                "a": "Each answer scores twelve representative breeds across living space, daily exercise cadence, handling experience, coat care, household mix, climate, size, and companionship style.",
            },
            {
                "q": "Can I retake the quiz if my living situation changes?",
                "a": "Yes. Selecting 'Restart Quiz' clears your previous quiz state and opens a fresh 8-question assessment.",
            },
        ]
        return cls.render(
            "quiz/home.html",
            existing_result=existing,
            page_faqs=quiz_faqs,
            active_nav="quiz",
        )

    @classmethod
    def restart(cls):
        user = g.current_user
        QuizResultModel.clear_for_user(user["id"])
        flash("Your previous quiz attempt has been cleared. Ready for a fresh match.", "info")
        return redirect(url_for("quiz.start"))

    @classmethod
    def start(cls):
        user = g.current_user
        if request.method == "POST":
            answers = {}
            missing = []
            for q in QUIZ_QUESTIONS:
                val = request.form.get(q["id"], "").strip()
                valid_vals = {opt["value"] for opt in q["options"]}
                if val not in valid_vals:
                    missing.append(q["id"])
                else:
                    answers[q["id"]] = val

            if missing:
                flash("Please answer all eight questions before generating your breed match.", "error")
                return cls.render(
                    "quiz/quiz.html",
                    questions=QUIZ_QUESTIONS,
                    selected_answers=answers,
                    active_nav="quiz",
                )

            evaluation = evaluate_breed_quiz(answers)
            QuizResultModel.create_attempt(user["id"], evaluation)
            ActivityModel.record(
                user["id"],
                "quiz",
                "breed_match",
                f"Breed Match Quiz ({evaluation['top_3'][0]['name']})",
                {"top_breed": evaluation["top_3"][0]["name"]},
            )
            return redirect(url_for("quiz.result"))

        return cls.render(
            "quiz/quiz.html",
            questions=QUIZ_QUESTIONS,
            selected_answers={},
            active_nav="quiz",
        )
