from flask import Blueprint
from app.auth import login_required
from app.controllers.quiz_controller import QuizController

quiz_bp = Blueprint("quiz", __name__)

quiz_bp.add_url_rule("/quiz", view_func=login_required(QuizController.home), methods=["GET"])
quiz_bp.add_url_rule("/quiz/start", view_func=login_required(QuizController.start), methods=["GET", "POST"])
quiz_bp.add_url_rule("/quiz/restart", view_func=login_required(QuizController.restart), methods=["POST"])
quiz_bp.add_url_rule("/quiz/result", view_func=login_required(QuizController.result), methods=["GET", "POST"])