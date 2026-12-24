from datetime import datetime, timedelta
from flask import request, g, abort, flash
from app.controllers.base_controller import BaseController
from app.models.activity import ActivityModel
from app.services.calculators import (
    CALCULATOR_CATALOG,
    CALCULATOR_MAP,
    calculate_dog_age,
    calculate_dog_food,
    calculate_dog_growth,
    calculate_puppy_weight,
    calculate_dog_pregnancy,
    generate_dog_names,
)


CALCULATOR_ALIASES = {
    "dogname-generator": "dogname",
    "dognamegenerator": "dogname",
}


class CalculatorController(BaseController):
    """Protected controller for /calculators home and all 6 individual calculators."""

    @classmethod
    def home(cls):
        calc_faqs = [
            {
                "q": "Which Resonance calculator should I run first for a new puppy?",
                "a": "Start with the Puppy Weight Predictor to project adult target size, then run the Dog Food Calculator for weekly calorie adjustments.",
            },
            {
                "q": "Does Resonance save which calculators I use most?",
                "a": "Yes. Each calculation is logged to your account so your Profile highlights your most-used tools automatically.",
            },
            {
                "q": "How often should I recalculate my dog's food portions?",
                "a": "Recalculate monthly during puppyhood, whenever activity levels shift seasonally, or after neutering/spaying.",
            },
        ]
        return cls.render(
            "calculators/home.html",
            calculators=CALCULATOR_CATALOG,
            page_faqs=calc_faqs,
            active_nav="calculators",
        )

    @classmethod
    def show(cls, calculatorname: str):
        slug = CALCULATOR_ALIASES.get(calculatorname.lower(), calculatorname.lower())
        meta = CALCULATOR_MAP.get(slug)
        if not meta:
            abort(404)

        user_id = g.current_user["id"]
        result = None
        inputs = {}

        if slug == "dogage":
            inputs = {
                "years": request.form.get("years", "3"),
                "months": request.form.get("months", "0"),
                "size": request.form.get("size", "medium"),
            }
            if request.method == "POST":
                try:
                    yrs = float(inputs["years"])
                    mos = int(inputs["months"])
                    result = calculate_dog_age(yrs, mos, inputs["size"])
                    ActivityModel.record(user_id, "calculator", slug, meta["name"], inputs)
                except ValueError:
                    flash("Please enter valid numeric values for years and months.", "error")
            else:
                result = calculate_dog_age(3, 0, "medium")

            return cls.render(
                "calculators/dogage.html",
                calc=meta,
                inputs=inputs,
                result=result,
                active_nav="calculators",
            )

        if slug == "dogfood":
            inputs = {
                "weight_lbs": request.form.get("weight_lbs", "45"),
                "life_stage": request.form.get("life_stage", "adult_neutered"),
                "activity_level": request.form.get("activity_level", "moderate"),
                "kcal_per_cup": request.form.get("kcal_per_cup", "380"),
            }
            if request.method == "POST":
                try:
                    result = calculate_dog_food(
                        float(inputs["weight_lbs"]),
                        inputs["life_stage"],
                        inputs["activity_level"],
                        float(inputs["kcal_per_cup"]),
                    )
                    ActivityModel.record(user_id, "calculator", slug, meta["name"], inputs)
                except ValueError:
                    flash("Please enter valid numeric weight and calorie density.", "error")
            else:
                result = calculate_dog_food(45, "adult_neutered", "moderate", 380)

            return cls.render(
                "calculators/dogfood.html",
                calc=meta,
                inputs=inputs,
                result=result,
                active_nav="calculators",
            )
