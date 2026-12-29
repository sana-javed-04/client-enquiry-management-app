"""Application settings. Override with environment variables in production."""

import os
from datetime import timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Default team login (change before deployment!):
#   username: admin          password: Sovelux@123
# Only the password *hash* is kept here. Generate a new one with:
#   python scripts/hash_password.py
# then set TEAM_USERNAME / TEAM_PASSWORD_HASH in the environment (see .env.example).
_DEFAULT_PASSWORD_HASH = (
    "scrypt:32768:8:1$pRO62TSQBRHH3SFm$"
    "47affbc1afc5cfadb142790d8a2b530ce511f6dd1f4088fc1bd854979a9ffeb1d13c6f1b06fbfdc5d66b040d2e5f26b3423dfba05cf57a76ee766c59d752af54"
)


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    DATABASE = os.environ.get(
        "DATABASE_PATH", str(BASE_DIR / "instance" / "enquiries.db")
    )
    # Add fictional sample enquiries when the table is empty (first run).
    SEED_SAMPLE_DATA = os.environ.get("SEED_SAMPLE_DATA", "1") == "1"
    JSON_SORT_KEYS = False

    # --- Team login (dashboard protection) ---
    TEAM_USERNAME = os.environ.get("TEAM_USERNAME", "admin")
    TEAM_PASSWORD_HASH = os.environ.get("TEAM_PASSWORD_HASH", _DEFAULT_PASSWORD_HASH)
    LOGIN_MAX_ATTEMPTS = 5
    LOGIN_LOCKOUT_SECONDS = 300  # 5 minutes

    # --- Session cookie hardening ---
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    # Set SESSION_COOKIE_SECURE=1 when the site runs on HTTPS.
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "0") == "1"


class TestConfig(Config):
    TESTING = True
    DATABASE = ":memory:"
    SEED_SAMPLE_DATA = False
