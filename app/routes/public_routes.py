from flask import Blueprint
from app.controllers.public_controller import PublicController

public_bp = Blueprint("public", __name__)

public_bp.add_url_rule("/", view_func=PublicController.home, methods=["GET"])
public_bp.add_url_rule("/about", view_func=PublicController.about, methods=["GET"])
public_bp.add_url_rule("/contact", view_func=PublicController.contact, methods=["GET", "POST"])
public_bp.add_url_rule("/privacy", view_func=PublicController.privacy, methods=["GET"])
public_bp.add_url_rule("/terms", view_func=PublicController.terms, methods=["GET"])