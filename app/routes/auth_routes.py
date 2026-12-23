from flask import Blueprint
from app.auth import login_required
from app.controllers.auth_controller import AuthController

auth_bp = Blueprint("auth", __name__)

auth_bp.add_url_rule("/signup", view_func=AuthController.signup, methods=["GET", "POST"])
auth_bp.add_url_rule("/login", view_func=AuthController.login, methods=["GET", "POST"])
auth_bp.add_url_rule("/logout", view_func=AuthController.logout, methods=["POST"])

auth_bp.add_url_rule("/profile", view_func=login_required(AuthController.profile), methods=["GET"])
auth_bp.add_url_rule("/profile/update", view_func=login_required(AuthController.update_profile), methods=["POST"])
auth_bp.add_url_rule("/profile/dogs/add", view_func=login_required(AuthController.add_dog), methods=["POST"])
auth_bp.add_url_rule("/profile/dogs/<int:record_id>/update", view_func=login_required(AuthController.update_dog), methods=["POST"])
auth_bp.add_url_rule("/profile/dogs/<int:record_id>/delete", view_func=login_required(AuthController.delete_dog), methods=["POST"])
auth_bp.add_url_rule("/profile/activity/clear", view_func=login_required(AuthController.clear_activity), methods=["POST"])
auth_bp.add_url_rule("/profile/delete", view_func=login_required(AuthController.delete_account), methods=["POST"])