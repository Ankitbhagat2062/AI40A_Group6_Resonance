from flask import Blueprint
from app.auth import login_required
from app.controllers.calculator_controller import CalculatorController

calculator_bp = Blueprint("calculators", __name__)

calculator_bp.add_url_rule("/calculators", view_func=login_required(CalculatorController.home), methods=["GET"])
calculator_bp.add_url_rule("/calculator/<calculatorname>", view_func=login_required(CalculatorController.show), methods=["GET", "POST"])