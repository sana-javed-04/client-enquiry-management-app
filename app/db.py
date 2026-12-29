"""SQLite connection handling, schema creation and fictional seed data."""

import sqlite3
import uuid
from datetime import datetime, timedelta
from pathlib import Path

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS enquiries (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL,
    email      TEXT NOT NULL,
    service    TEXT NOT NULL,
    message    TEXT NOT NULL,
    status     TEXT NOT NULL DEFAULT 'New',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_enquiries_status  ON enquiries(status);
CREATE INDEX IF NOT EXISTS idx_enquiries_created ON enquiries(created_at DESC);
"""

# Fictional sample data only — one enquiry per status so every summary card
# and every filter button has something to show on the first run.
# (name, email, service, message, status, days_ago)
SAMPLE_ENQUIRIES = [
    ("Ayesha Khan", "ayesha@example.com", "Web Development",
     "We need a company website with a contact page and a services section.",
     "New", 0),
    ("Bilal Ahmed", "bilal@example.com", "Mobile App Development",
     "Looking for an Android and iOS app for our delivery business.",
     "New", 1),
    ("Fatima Noor", "fatima@example.com", "UI/UX Design",
     "Our dashboard feels confusing. We want a cleaner design for our users.",
     "In Review", 2),
    ("Usman Tariq", "usman@example.com", "Software Development",
     "We need custom inventory software for our warehouse team.",
     "Contacted", 3),
    ("Hira Shahid", "hira@example.com", "Web Development",
     "Please redesign our landing page. This enquiry was completed last week.",
     "Closed", 6),
    ("Ali Raza", "ali@example.com", "Other",
     "Can you maintain our existing website on a monthly basis?",
     "Closed", 8),
]


def get_db() -> sqlite3.Connection:
    """Return one connection per request, created on first use."""
    if "db" not in g:
        database = current_app.config.get("DATABASE") or current_app.config["DATABASE_PATH"]
        if database != ":memory:":
            Path(database).parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(database, uri=database.startswith("file:"))
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app) -> None:
    """Create tables (and seed samples) once when the app starts."""
    if app.config.get("DATABASE") == ":memory:":
        # Shared-cache in-memory DB: survives per-request connections,
        # unique per app instance so tests stay isolated.
        app.config["DATABASE"] = f"file:enquiries-{uuid.uuid4().hex}?mode=memory&cache=shared"
        app.extensions["db_anchor"] = sqlite3.connect(app.config["DATABASE"], uri=True)
    with app.app_context():
        db = get_db()
        db.executescript(SCHEMA)
        _migrate(db)
        if app.config.get("SEED_SAMPLE_DATA"):
            count = db.execute("SELECT COUNT(*) FROM enquiries").fetchone()[0]
            if count == 0:
                today = datetime.now()
                db.executemany(
                    "INSERT INTO enquiries"
                    " (name, email, service, message, status, created_at, updated_at)"
                    " VALUES (?, ?, ?, ?, ?, ?, ?)",
                    [
                        (name, email, service, message, status,
                         (today - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S"),
                         (today - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S"))
                        for name, email, service, message, status, days
                        in SAMPLE_ENQUIRIES
                    ],
                )
        db.commit()


def _migrate(db) -> None:
    """Upgrade an existing database in place, without losing any enquiries.

    Older databases may not have the updated_at column yet; add it and
    backfill it from created_at so existing rows keep working.
    """
    columns = {row[1] for row in db.execute("PRAGMA table_info(enquiries)")}
    if "updated_at" not in columns:
        db.execute("ALTER TABLE enquiries ADD COLUMN updated_at TEXT")
        db.execute("UPDATE enquiries SET updated_at = created_at")
    db.execute(
        "UPDATE enquiries SET status = 'New'"
        " WHERE status IS NULL OR TRIM(status) = ''"
    )
