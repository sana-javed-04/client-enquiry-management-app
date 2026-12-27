"""Business logic for enquiries.

Routes call this layer, and this layer calls the repository. Keeping
the rules here (instead of inside routes) makes them reusable and easy
to test without starting the web server.
"""

from datetime import datetime

from app.constants import STATUSES
from app.repositories import enquiry_repository as repo
from app.utils.validation import validate_enquiry, validate_status


class ValidationError(Exception):
    """Raised when user input is invalid; carries per-field messages."""

    def __init__(self, errors):
        super().__init__("Validation failed")
        self.errors = errors


class NotFoundError(Exception):
    """Raised when an enquiry id does not exist."""


def list_enquiries(search="", service="", status=""):
    enquiries = repo.list_enquiries(
        search=search.strip(), service=service.strip(), status=status.strip()
    )
    counts = repo.count_by_status()
    stats = {"total": sum(counts.values())}
    stats.update({name: counts.get(name, 0) for name in STATUSES})
    return {"enquiries": enquiries, "stats": stats}


def get_enquiry(enquiry_id):
    enquiry = repo.get_enquiry(enquiry_id)
    if enquiry is None:
        raise NotFoundError("Enquiry not found.")
    return enquiry


def create_enquiry(payload):
    data, errors = validate_enquiry(payload)
    if errors:
        raise ValidationError(errors)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    return repo.create_enquiry(data, created_at)


def change_status(enquiry_id, payload):
    status, error = validate_status(payload)
    if error:
        raise ValidationError({"status": error})
    get_enquiry(enquiry_id)  # raises NotFoundError for a wrong id
    return repo.update_status(enquiry_id, status)
