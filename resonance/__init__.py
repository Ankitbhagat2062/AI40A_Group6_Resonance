from pathlib import Path

from flask import Flask
from flask_cors import CORS

from resonance.config import Config
from resonance.extensions import db

ROOT = Path(__file__).resolve().parent.parent


def create_app(config_class: type[Config] | None = None) -> Flask:
    app = Flask(
        __name__,
        template_folder=str(ROOT / "templates"),
        static_folder=str(ROOT / "static"),
    )
    app.config.from_object(config_class or Config)

    db.init_app(app)
    CORS(app)

    from resonance import models  # noqa: F401
    from resonance.routes import bp

    app.register_blueprint(bp)

    with app.app_context():
        try:
            db.create_all()
        except Exception as exc:
            app.logger.warning("MySQL is not reachable yet (%s). Public pages still render.", exc)

    return app
