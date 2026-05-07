import os
from flask import Flask
from .config import config_map
from .extensions import db, login_manager, csrf

def create_app(config_name: str | None = None) -> Flask:
    if config_name is None:
        config_name = os.getenv("APP_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_map[config_name])

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from . import models  # noqa: F401

    from .routes.auth import auth_bp
    from .routes.dashboard import dashboard_bp
    from .routes.expenses import expenses_bp
    from .routes.income import income_bp
    from .routes.reports import reports_bp
    from .routes.predictions import predictions_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(expenses_bp)
    app.register_blueprint(income_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(predictions_bp)

    with app.app_context():
        db.create_all()

    return app
