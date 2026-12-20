from flask import Flask, abort
from flask_wtf.csrf import CSRFProtect
from config import Config
from app.database import db
from app.auth import load_current_user
from app.controllers.base_controller import BaseController


csrf = CSRFProtect()


def create_app(config_class=Config):
    """Flask application factory for Resonance."""
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )
    app.config.from_object(config_class)

    csrf.init_app(app)
    db.configure(app.config)
    db.init_schema()

    @app.before_request
    def attach_user():
        load_current_user()

    
    # Custom error handlers (403, 404, 500)
    @app.errorhandler(403)
    def forbidden_error(error):
        return BaseController.render("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found_error(error):
        return BaseController.render("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        return BaseController.render("errors/500.html"), 500

    # Dedicated routes to inspect error templates cleanly if desired
    @app.route("/test-403")
    def trigger_403():
        abort(403)

    return app