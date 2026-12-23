from flask import request, session, redirect, url_for, flash, g
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, FloatField, IntegerField
from wtforms.validators import DataRequired, Length, EqualTo, NumberRange, Regexp
from app.controllers.base_controller import BaseController
from app.models.user import UserModel
from app.models.user_record import DogRecordModel
from app.models.activity import ActivityModel
from app.models.quiz_result import QuizResultModel


EMAIL_REGEX = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class SignupForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    email = StringField("Email Address", validators=[DataRequired(), Regexp(EMAIL_REGEX, message="Enter a valid email address."), Length(max=190)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8, max=128)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )


class LoginForm(FlaskForm):
    email = StringField("Email Address", validators=[DataRequired(), Regexp(EMAIL_REGEX, message="Enter a valid email address."), Length(max=190)])
    password = PasswordField("Password", validators=[DataRequired()])


class ProfileUpdateForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    email = StringField("Email Address", validators=[DataRequired(), Regexp(EMAIL_REGEX, message="Enter a valid email address."), Length(max=190)])
    favorite_breed = StringField("Preferred Breed", validators=[Length(max=120)])
    bio = TextAreaField("About You & Your Dog", validators=[Length(max=500)])


class DogRecordForm(FlaskForm):
    dog_name = StringField("Dog's Name", validators=[DataRequired(), Length(min=1, max=120)])
    breed = StringField("Breed", validators=[DataRequired(), Length(min=2, max=120)])
    age_months = IntegerField("Age (Months)", validators=[DataRequired(), NumberRange(min=1, max=300)])
    weight_lbs = FloatField("Weight (lbs)", validators=[DataRequired(), NumberRange(min=1.0, max=280.0)])
    notes = TextAreaField("Care Notes", validators=[Length(max=400)])


class AuthController(BaseController):
    """Handles signup, login, logout, and the user Profile dashboard with full CRUD."""

    @classmethod
    def signup(cls):
        if getattr(g, "current_user", None):
            return redirect(url_for("auth.profile"))

        form = SignupForm()
        if request.method == "POST":
            if form.validate_on_submit():
                existing = UserModel.find_by_email(form.email.data)
                if existing:
                    flash("An account with that email already exists. Please sign in instead.", "error")
                else:
                    user_id = UserModel.create(
                        name=form.name.data,
                        email=form.email.data,
                        password=form.password.data,
                    )
                    session.clear()
                    session["user_id"] = user_id
                    flash("Welcome to Resonance. Your account is active.", "success")
                    return redirect(url_for("auth.profile"))
            else:
                flash("Please review the registration details below.", "error")

        return cls.render("signup.html", form=form, active_nav="signup")

    @classmethod
    def login(cls):
        if getattr(g, "current_user", None):
            return redirect(url_for("auth.profile"))

        form = LoginForm()
        next_url = cls.safe_redirect_target(request.args.get("next") or request.form.get("next"), default="/profile")

        if request.method == "POST":
            if form.validate_on_submit():
                user = UserModel.authenticate(form.email.data, form.password.data)
                if user:
                    session.clear()
                    session["user_id"] = user["id"]
                    flash(f"Signed in as {user['name']}.", "success")
                    return redirect(next_url)
                flash("Invalid email or password.", "error")
            else:
                flash("Please enter a valid email and password.", "error")

        return cls.render("login.html", form=form, next_url=next_url, active_nav="login")

    @classmethod
    def logout(cls):
        session.clear()
        flash("You have been signed out.", "info")
        return redirect(url_for("public.home"))

    @classmethod
    def profile(cls):
        user = g.current_user
        profile_form = ProfileUpdateForm(
            name=user["name"],
            email=user["email"],
            favorite_breed=user.get("favorite_breed", ""),
            bio=user.get("bio", ""),
        )
        dog_form = DogRecordForm()
        dogs = DogRecordModel.list_for_user(user["id"])
        analytics = ActivityModel.user_analytics(user["id"])
        latest_quiz = QuizResultModel.latest_for_user(user["id"])

        profile_faqs = [
            {
                "q": "How are my 'Best Features' determined?",
                "a": "Resonance summarizes your most frequently used calculators, most read articles, and saved quiz profile directly from your account activity.",
            },
            {
                "q": "What happens if I delete my data or account?",
                "a": "Deleting a dog record or clearing activity removes only those records; deleting your account permanently removes all personal records, quiz results, and logs.",
            },
        ]

        return cls.render(
            "profile.html",
            user=user,
            profile_form=profile_form,
            dog_form=dog_form,
            dogs=dogs,
            analytics=analytics,
            latest_quiz=latest_quiz,
            page_faqs=profile_faqs,
            active_nav="profile",
        )

    @classmethod
    def update_profile(cls):
        user = g.current_user
        form = ProfileUpdateForm()
        if form.validate_on_submit():
            new_email = form.email.data.strip().lower()
            existing = UserModel.find_by_email(new_email)
            if existing and existing["id"] != user["id"]:
                flash("That email address is already linked to another account.", "error")
            else:
                UserModel.update_profile(
                    user_id=user["id"],
                    name=form.name.data,
                    email=new_email,
                    bio=form.bio.data or "",
                    favorite_breed=form.favorite_breed.data or "",
                )
                flash("Account details updated.", "success")
        else:
            flash("Please provide a valid name and email address.", "error")
        return redirect(url_for("auth.profile"))

    @classmethod
    def add_dog(cls):
        user = g.current_user
        form = DogRecordForm()
        if form.validate_on_submit():
            DogRecordModel.create(
                user_id=user["id"],
                dog_name=form.dog_name.data,
                breed=form.breed.data,
                age_months=form.age_months.data,
                weight_lbs=form.weight_lbs.data,
                notes=form.notes.data or "",
            )
            flash(f"Added {form.dog_name.data} to your companion records.", "success")
        else:
            flash("Please verify your dog's name, breed, age, and weight.", "error")
        return redirect(url_for("auth.profile"))

    @classmethod
    def update_dog(cls, record_id: int):
        user = g.current_user
        form = DogRecordForm()
        if form.validate_on_submit():
            DogRecordModel.update_owned(
                record_id=record_id,
                user_id=user["id"],
                dog_name=form.dog_name.data,
                breed=form.breed.data,
                age_months=form.age_months.data,
                weight_lbs=form.weight_lbs.data,
                notes=form.notes.data or "",
            )
            flash("Companion record updated.", "success")
        else:
            flash("Could not update companion record—check numeric age and weight fields.", "error")
        return redirect(url_for("auth.profile"))

    @classmethod
    def delete_dog(cls, record_id: int):
        user = g.current_user
        DogRecordModel.delete_owned(record_id=record_id, user_id=user["id"])
        flash("Companion record removed.", "info")
        return redirect(url_for("auth.profile"))

    @classmethod
    def clear_activity(cls):
        user = g.current_user
        ActivityModel.clear_for_user(user["id"])
        QuizResultModel.clear_for_user(user["id"])
        flash("Your usage history and saved quiz records have been cleared.", "info")
        return redirect(url_for("auth.profile"))

    @classmethod
    def delete_account(cls):
        user = g.current_user
        UserModel.delete_by_id(user["id"])
        session.clear()
        flash("Your Resonance account and all associated data have been permanently deleted.", "info")
        return redirect(url_for("public.home"))