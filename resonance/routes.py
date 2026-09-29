from datetime import date, datetime

from flask import (
    Blueprint,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    url_for,
)

from resonance.auth import clerk_required, hydrate_user
from resonance.calculations import CanineAnalyticsFacade, CalculationError
from resonance.charting import weight_chart_svg
from resonance.email_service import mailer
from resonance.extensions import db
from resonance.models import ContactInquiry, Pet, WeightRecord

bp = Blueprint("main", __name__)

ACTIVITY_CHOICES = [
    ("sedentary", "Sedentary / obese-prone"),
    ("typical", "Typical adult"),
    ("active", "Active / sporting"),
    ("working", "Working / highly active"),
    ("weight_loss", "Weight-loss plan"),
]


@bp.app_context_processor
def inject_globals():
    return {
        "current_user": getattr(g, "user", None),
        "clerk_pk": current_app.config.get("CLERK_PUBLISHABLE_KEY", ""),
        "now": datetime.utcnow(),
    }


@bp.before_app_request
def load_optional_user():
    if request.endpoint in {"static"}:
        return
    hydrate_user()


def _analytics(pet: Pet):
    latest = pet.latest_weight()
    if latest is None:
        return None
    records = list(pet.weight_records)
    if pet.birth_date:
        ages = [pet.age_years(row.recorded_on) or 0.0 for row in records]
    else:
        origin = records[0].recorded_on
        ages = [(row.recorded_on - origin).days / 365.25 for row in records]
    weights = [row.weight_kg for row in records]
    facade = CanineAnalyticsFacade(
        weight_kg=latest.weight_kg,
        activity_level=pet.activity_level,
        reproductive_status=pet.reproductive_status,
        age_years=pet.age_years(),
        target_weight_kg=pet.target_weight_kg,
        ages_years=ages,
        weights_kg=weights,
        chart_svg_builder=weight_chart_svg,
    )
    return facade.build()


@bp.get("/")
def home():
    return render_template("index.html")


@bp.get("/about")
def about():
    return render_template("about.html")


@bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip()
        topic = (request.form.get("topic") or "general").strip()
        message = (request.form.get("message") or "").strip()
        if not name or not email or not message:
            flash("Name, email, and a message are required.", "error")
            return render_template("contact.html"), 400
        inquiry = ContactInquiry(
            name=name, email=email, topic=topic, message=message
        )
        db.session.add(inquiry)
        db.session.commit()
        try:
            mailer.send_contact_notification(name, email, topic, message)
            mailer.send_contact_receipt(name, email)
            flash("Sent. A confirmation is on its way to your inbox.", "success")
        except Exception:
            flash(
                "Saved locally, but Resend could not send mail. Check API keys.",
                "error",
            )
        return redirect(url_for("main.contact"))
    return render_template("contact.html")


@bp.get("/sign-in")
def sign_in():
    if getattr(g, "user", None):
        return redirect(url_for("main.dashboard"))
    return render_template("auth/sign_in.html", mode="sign-in")


@bp.get("/sign-up")
def sign_up():
    if getattr(g, "user", None):
        return redirect(url_for("main.dashboard"))
    return render_template("auth/sign_in.html", mode="sign-up")


@bp.get("/dashboard")
@clerk_required
def dashboard():
    pets = Pet.for_owner(g.user.id)
    cards = []
    for pet in pets:
        try:
            bundle = _analytics(pet)
        except CalculationError:
            bundle = None
        cards.append({"pet": pet, "analytics": bundle})
    return render_template("dashboard.html", cards=cards)


@bp.route("/pets/new", methods=["GET", "POST"])
@clerk_required
def pet_new():
    if request.method == "POST":
        pet = _pet_from_form(Pet(user_id=g.user.id))
        db.session.add(pet)
        db.session.commit()
        flash(f"{pet.name} is on the roster.", "success")
        return redirect(url_for("main.pet_detail", pet_id=pet.id))
    return render_template(
        "pets/form.html", pet=None, activity_choices=ACTIVITY_CHOICES
    )


@bp.route("/pets/<int:pet_id>/edit", methods=["GET", "POST"])
@clerk_required
def pet_edit(pet_id: int):
    pet = Pet.get_owned(pet_id, g.user.id)
    if pet is None:
        abort_not_found()
    if request.method == "POST":
        _pet_from_form(pet)
        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("main.pet_detail", pet_id=pet.id))
    return render_template(
        "pets/form.html", pet=pet, activity_choices=ACTIVITY_CHOICES
    )


@bp.get("/pets/<int:pet_id>")
@clerk_required
def pet_detail(pet_id: int):
    pet = Pet.get_owned(pet_id, g.user.id)
    if pet is None:
        abort_not_found()
    bundle = None
    error = None
    try:
        bundle = _analytics(pet)
    except CalculationError as exc:
        error = str(exc)
    return render_template(
        "pets/detail.html", pet=pet, analytics=bundle, calc_error=error
    )


@bp.post("/pets/<int:pet_id>/weights")
@clerk_required
def pet_add_weight(pet_id: int):
    pet = Pet.get_owned(pet_id, g.user.id)
    if pet is None:
        abort_not_found()
    try:
        recorded_on = date.fromisoformat(request.form.get("recorded_on", ""))
        weight_kg = float(request.form.get("weight_kg", ""))
        if weight_kg <= 0:
            raise ValueError
    except ValueError:
        flash("Enter a valid date and a positive weight in kilograms.", "error")
        return redirect(url_for("main.pet_detail", pet_id=pet.id))
    db.session.add(
        WeightRecord(pet_id=pet.id, recorded_on=recorded_on, weight_kg=weight_kg)
    )
    db.session.commit()
    flash("Weight logged.", "success")
    return redirect(url_for("main.pet_detail", pet_id=pet.id))


@bp.post("/pets/<int:pet_id>/weights/<int:record_id>/delete")
@clerk_required
def pet_delete_weight(pet_id: int, record_id: int):
    pet = Pet.get_owned(pet_id, g.user.id)
    if pet is None:
        abort_not_found()
    record = db.session.get(WeightRecord, record_id)
    if record is None or record.pet_id != pet.id:
        abort_not_found()
    db.session.delete(record)
    db.session.commit()
    flash("Weigh-in removed.", "success")
    return redirect(url_for("main.pet_detail", pet_id=pet.id))


@bp.post("/pets/<int:pet_id>/delete")
@clerk_required
def pet_delete(pet_id: int):
    pet = Pet.get_owned(pet_id, g.user.id)
    if pet is None:
        abort_not_found()
    name = pet.name
    db.session.delete(pet)
    db.session.commit()
    flash(f"{name} and all weight history were removed.", "success")
    return redirect(url_for("main.dashboard"))


@bp.get("/lab")
def lab():
    return render_template("lab.html")


@bp.app_errorhandler(404)
def not_found(_e):
    return render_template("errors/404.html"), 404


def abort_not_found():
    from flask import abort

    abort(404)


def _pet_from_form(pet: Pet) -> Pet:
    pet.name = (request.form.get("name") or "").strip() or "Unnamed"
    pet.breed = (request.form.get("breed") or "").strip()
    pet.sex = request.form.get("sex") or "unknown"
    pet.reproductive_status = request.form.get("reproductive_status") or "neutered"
    pet.activity_level = request.form.get("activity_level") or "typical"
    pet.notes = (request.form.get("notes") or "").strip()
    birth = (request.form.get("birth_date") or "").strip()
    pet.birth_date = date.fromisoformat(birth) if birth else None
    target = (request.form.get("target_weight_kg") or "").strip()
    pet.target_weight_kg = float(target) if target else None
    return pet
