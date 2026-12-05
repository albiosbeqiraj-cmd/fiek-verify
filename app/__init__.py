import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask
from flask_wtf.csrf import CSRFProtect


csrf = CSRFProtect()
BASE_DIR = Path(__file__).resolve().parent.parent


def create_app(test_config=None):
    load_dotenv(BASE_DIR / ".env")

    app = Flask(__name__)

    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY"),
        REGISTRY_BASE_URL=os.getenv(
            "REGISTRY_BASE_URL",
            "http://localhost:6060",
        ).rstrip("/"),
        PUBLIC_BASE_URL=os.getenv(
            "PUBLIC_BASE_URL",
            "http://localhost:5000",
        ).rstrip("/"),
        ORGANIZER_USERNAME=os.getenv(
            "ORGANIZER_USERNAME", "organizer"
        ),
        ORGANIZER_PASSWORD_HASH=os.getenv(
            "ORGANIZER_PASSWORD_HASH"
        ),
        ISSUER="FIEK Verify Demo Organizer",
        DATABASE_PATH=str(
            BASE_DIR / os.getenv(
                "DATABASE_PATH",
                "instance/fiek_verify.db",
            )
        ),
        REGISTRY_TIMEOUT=int(
            os.getenv("REGISTRY_TIMEOUT", "60")
        ),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=64 * 1024,
    )

    app.config["SESSION_COOKIE_SECURE"] = app.config["PUBLIC_BASE_URL"].startswith("https://")

    if test_config is not None:
        app.config.update(test_config)

    if not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY is required")

    if not app.config["ORGANIZER_PASSWORD_HASH"]:
        raise RuntimeError(
            "ORGANIZER_PASSWORD_HASH is required"
        )

    csrf.init_app(app)

    from . import database
    database.init_app(app)

    from .routes import bp
    app.register_blueprint(bp)

    @app.get("/health")
    def health():
        return {
            "application": "FIEK Verify",
            "status": "ok",
        }

    return app
