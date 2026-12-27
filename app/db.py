"""SQLite database setup.

Only this module knows where the database file lives and how its table
is created. The rest of the app asks for a connection through get_db().
"""

import sqlite3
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
    created_at TEXT NOT NULL
);
"""

# Fictional sample data, added only when the table is empty.
SAMPLE_ENQUIRIES = [
    ("Ali Raza", "ali.raza@example.com", "Web Development",
     "I need a simple website for my small shop. Please share the price and time needed.",
     "New", 0),
    ("Fatima Noor", "fatima.noor@example.com", "Mobile App Development",
     "We want an Android app for taking orders from our customers.",
     "In Review", 1),
    ("Ahmed Khan", "ahmed.khan@example.com", "UI/UX Design",
     "Our current app design looks old. We need a clean and easy design.",
     "Contacted", 2),
    ("Ayesha Malik", "ayesha.malik@example.com", "Web Development",
     "I want an online store where customers can see products and place orders.",
     "New", 3),
    ("Usman Tariq", "usman.tariq@example.com", "Software Development",
     "We need a small system to manage our daily records and reports.",
     "Closed", 5),
]


def get_db():
    """Return one database connection per request, creating it if needed."""
    if "db" not in g:
        db_path = Path(current_app.config["DATABASE_PATH"])
        db_path.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app):
    """Create the table (and sample data) when the app starts."""
    with app.app_context():
        db = get_db()
        db.execute(SCHEMA)
        count = db.execute("SELECT COUNT(*) FROM enquiries").fetchone()[0]
        if count == 0 and app.config.get("SEED_SAMPLE_DATA", True):
            today = datetime.now()
            db.executemany(
                "INSERT INTO enquiries (name, email, service, message, status, created_at)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                [
                    (name, email, service, message, status,
                     (today - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M"))
                    for name, email, service, message, status, days_ago in SAMPLE_ENQUIRIES
                ],
            )
        db.commit()
