from flask import Blueprint
from app.auth import login_required, admin_required
from app.controllers.user_controller import UserController

user_bp = Blueprint("users", __name__)

user_bp.add_url_rule("/admin", endpoint="admin_home", view_func=login_required(admin_required(UserController.admin_home)), methods=["GET"])
user_bp.add_url_rule("/admin/analytics", endpoint="analytics", view_func=login_required(admin_required(UserController.analytics)), methods=["GET"])
user_bp.add_url_rule("/admin/users", endpoint="list_users", view_func=login_required(admin_required(UserController.list_users)), methods=["GET"])
user_bp.add_url_rule("/admin/users/<int:user_id>/role", endpoint="toggle_role", view_func=login_required(admin_required(UserController.toggle_role)), methods=["POST"])
user_bp.add_url_rule("/admin/users/<int:user_id>/delete", endpoint="delete_user", view_func=login_required(admin_required(UserController.delete_user)), methods=["POST"])

user_bp.add_url_rule("/admin/blog/new", endpoint="create_page", view_func=login_required(admin_required(UserController.create_page)), methods=["GET"])
user_bp.add_url_rule("/admin/blog/new", endpoint="create_submit", view_func=login_required(admin_required(UserController.create_submit)), methods=["POST"])
user_bp.add_url_rule(
    "/admin/blog",
    endpoint="blog_list",
    view_func=login_required(admin_required(UserController.blog_list)),
    methods=["GET"],
)
user_bp.add_url_rule(
    "/admin/blog/edit/<blog_id>",
    endpoint="edit_page",
    view_func=login_required(admin_required(UserController.edit_page)),
    methods=["GET"],
)
user_bp.add_url_rule(
    "/admin/blog/edit/<blog_id>",
    endpoint="edit_submit",
    view_func=login_required(admin_required(UserController.edit_submit)),
    methods=["POST"],
)
user_bp.add_url_rule(
    "/admin/blog/delete/<blog_id>",
    endpoint="delete_blog",
    view_func=login_required(admin_required(UserController.delete_blog)),
    methods=["POST"],
)
user_bp.add_url_rule(
    "/admin/blog/bulk-delete",
    endpoint="bulk_delete_blogs",
    view_func=login_required(admin_required(UserController.bulk_delete_blogs)),
    methods=["POST"],
)