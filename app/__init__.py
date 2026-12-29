"""Application factory.

``create_app`` builds a fresh app instance, which keeps tests isolated and
makes the project easy to extend (add a blueprint, register it here).
"""

from flask import Flask, jsonify, request

from app.config import Config
from app.db import close_db, init_db
from app.routes.api import api_bp
from app.routes.pages import pages_bp


def create_app(config_object=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_object)

    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp)
    app.teardown_appcontext(close_db)

    init_db(app)
    _register_error_handlers(app)
    _register_security_headers(app)
    return app


def _register_security_headers(app: Flask) -> None:
    @app.after_request
    def add_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self'; "
            "script-src 'self'; base-uri 'self'; form-action 'self'",
        )
        return response


def _register_error_handlers(app: Flask) -> None:
    """API callers always get JSON; page visitors get a plain message."""

    def handle(error):
        if request.path.startswith("/api/"):
            return jsonify(
                {"success": False, "message": error.name}
            ), error.code
        return f"<h1>{error.code} — {error.name}</h1><p><a href='/'>Go home</a></p>", error.code

    for code in (404, 405, 500):
        app.register_error_handler(code, handle)
