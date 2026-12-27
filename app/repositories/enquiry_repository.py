"""Database queries for enquiries.

This is the only place SQL for enquiries is written. If the database
changes later (for example to PostgreSQL), only this file needs editing.
"""

from app.db import get_db


def _to_dict(row):
    return dict(row) if row is not None else None


def list_enquiries(search="", service="", status=""):
    """Return enquiries, newest first, with optional search and filters."""
    query = "SELECT * FROM enquiries WHERE 1 = 1"
    params = []

    if search:
        query += " AND (name LIKE ? OR email LIKE ? OR service LIKE ?)"
        like = f"%{search}%"
        params += [like, like, like]
    if service:
        query += " AND service = ?"
        params.append(service)
    if status:
        query += " AND status = ?"
        params.append(status)

    query += " ORDER BY created_at DESC, id DESC"
    rows = get_db().execute(query, params).fetchall()
    return [_to_dict(row) for row in rows]


def get_enquiry(enquiry_id):
    row = get_db().execute(
        "SELECT * FROM enquiries WHERE id = ?", (enquiry_id,)
    ).fetchone()
    return _to_dict(row)


def create_enquiry(data, created_at):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO enquiries (name, email, service, message, status, created_at)"
        " VALUES (?, ?, ?, ?, 'New', ?)",
        (data["name"], data["email"], data["service"], data["message"], created_at),
    )
    db.commit()
    return get_enquiry(cursor.lastrowid)


def update_status(enquiry_id, status):
    db = get_db()
    db.execute("UPDATE enquiries SET status = ? WHERE id = ?", (status, enquiry_id))
    db.commit()
    return get_enquiry(enquiry_id)


def count_by_status():
    rows = get_db().execute(
        "SELECT status, COUNT(*) AS total FROM enquiries GROUP BY status"
    ).fetchall()
    return {row["status"]: row["total"] for row in rows}
