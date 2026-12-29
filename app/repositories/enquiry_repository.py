"""All SQL for enquiries lives here — and nowhere else.

Routes and services never write SQL, so swapping SQLite for PostgreSQL or
MongoDB later means rewriting this one file.
"""

from app.constants import STATUSES
from app.db import get_db

COLUMNS = "id, name, email, service, message, status, created_at, updated_at"


def _to_dict(row) -> dict | None:
    return dict(row) if row is not None else None


def create(data: dict, status: str) -> dict:
    db = get_db()
    cursor = db.execute(
        "INSERT INTO enquiries"
        " (name, email, service, message, status, created_at, updated_at)"
        " VALUES (?, ?, ?, ?, ?, datetime('now'), datetime('now'))",
        (data["name"], data["email"], data["service"], data["message"], status),
    )
    db.commit()
    return get_by_id(cursor.lastrowid)


def get_by_id(enquiry_id: int) -> dict | None:
    row = get_db().execute(
        f"SELECT {COLUMNS} FROM enquiries WHERE id = ?", (enquiry_id,)
    ).fetchone()
    return _to_dict(row)


def list_enquiries(search: str = "", status: str = "", service: str = "") -> list[dict]:
    """Newest first, optionally filtered by status/service and searched.

    Search matches name, email or service (case-insensitive).
    """
    clauses, params = [], []
    if status:
        clauses.append("status = ?")
        params.append(status)
    if service:
        clauses.append("service = ?")
        params.append(service)
    if search:
        clauses.append("(name LIKE ? OR email LIKE ? OR service LIKE ?)")
        term = f"%{search}%"
        params.extend([term, term, term])

    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = get_db().execute(
        f"SELECT {COLUMNS} FROM enquiries {where} ORDER BY created_at DESC, id DESC",
        params,
    ).fetchall()
    return [dict(row) for row in rows]


def summary_counts() -> dict:
    """Counts for the summary cards, calculated from ALL saved enquiries.

    Deliberately ignores any active filter/search: the cards always describe
    the whole inbox, while the list below shows the filtered view.
    Every status key is always present (0 when none), so the frontend never
    has to guess.
    """
    rows = get_db().execute(
        "SELECT status, COUNT(*) AS total FROM enquiries GROUP BY status"
    ).fetchall()
    by_status = {status: 0 for status in STATUSES}
    for row in rows:
        if row["status"] in by_status:
            by_status[row["status"]] = row["total"]
    return {"total": sum(by_status.values()), "by_status": by_status}


def update_status(enquiry_id: int, status: str) -> dict | None:
    db = get_db()
    cursor = db.execute(
        "UPDATE enquiries SET status = ?, updated_at = datetime('now')"
        " WHERE id = ?",
        (status, enquiry_id),
    )
    db.commit()
    return get_by_id(enquiry_id) if cursor.rowcount else None
