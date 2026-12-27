"""Application factory.

create_app() builds and configures the Flask app. Using a factory
(instead of one global app) keeps the project testable and reusable.
"""

from flask import Flask, jsonify

from app.config import Config
from app.db import close_db, init_db
from app.routes.api import api_bp
from app.routes.pages import pages_bp


def create_app(config_overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_overrides:
        app.config.update(config_overrides)

    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp)
    app.teardown_appcontext(close_db)

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"success": False, "message": "Page not found."}), 404

    @app.errorhandler(500)
    def server_error(_error):
        return jsonify(
            {"success": False, "message": "Something went wrong. Please try again."}
        ), 500

    init_db(app)
    return app
