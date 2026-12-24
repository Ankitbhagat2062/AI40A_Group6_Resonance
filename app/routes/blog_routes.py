from flask import Blueprint
from app.auth import login_required
from app.controllers.blog_controller import BlogController

blog_bp = Blueprint("blog", __name__)

blog_bp.add_url_rule("/blog", view_func=login_required(BlogController.index), methods=["GET"])
blog_bp.add_url_rule("/blog/<article_id>", view_func=login_required(BlogController.article), methods=["GET"])