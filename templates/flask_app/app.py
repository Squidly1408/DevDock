"""Flask application factory."""

from flask import Flask
from blueprints.main import main_bp


def create_app(config=None):
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_mapping(
        SECRET_KEY="change-me-in-production",
        DEBUG=True,
    )
    if config:
        app.config.update(config)

    app.register_blueprint(main_bp)
    return app
