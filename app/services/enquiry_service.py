"""Business rules for enquiries.

The service layer sits between HTTP routes and the repository: routes stay
thin, and these rules can be reused (e.g. by a future admin CLI) and unit
tested without HTTP.
"""

from app.constants import ALL_FILTER, DEFAULT_STATUS, SERVICES, STATUSES
from app.repositories import enquiry_repository as repo
from app.utils.validation import validate_enquiry, validate_status


class ValidationError(Exception):
    def __init__(self, errors: dict):
        super().__init__("Validation failed")
        self.errors = errors


class NotFoundError(Exception):
    pass


def create_enquiry(payload) -> dict:
    data, errors = validate_enquiry(payload)
    if errors:
        raise ValidationError(errors)
    return repo.create(data, status=DEFAULT_STATUS)


def get_enquiry(enquiry_id: int) -> dict:
    enquiry = repo.get_by_id(enquiry_id)
    if enquiry is None:
        raise NotFoundError("That enquiry could not be found.")
    return enquiry


def normalise_status_filter(value: str) -> str:
    """Map the UI filter to a stored status: 'All'/unknown -> no filter."""
    return value if value in STATUSES else ""


def list_enquiries(search: str = "", status: str = "", service: str = "") -> dict:
    """Filtered list + whole-inbox summary, in one response for the dashboard."""
    search = (search or "").strip()[:100]
    status_filter = normalise_status_filter((status or "").strip())
    service_filter = service if service in SERVICES else ""

    items = repo.list_enquiries(
        search=search, status=status_filter, service=service_filter
    )
    summary = repo.summary_counts()
    return {
        "items": items,
        "summary": summary,
        "filters": {
            "search": search,
            "status": status_filter or ALL_FILTER,
            "service": service_filter,
        },
        "showing": len(items),
        "total": summary["total"],
    }


def get_summary() -> dict:
    """Summary counts on their own (reusable by any future screen/widget)."""
    return repo.summary_counts()


def change_status(enquiry_id: int, payload) -> dict:
    status, errors = validate_status(payload)
    if errors:
        raise ValidationError(errors)
    enquiry = repo.update_status(enquiry_id, status)
    if enquiry is None:
        raise NotFoundError("That enquiry could not be found.")
    # Return fresh counts too, so cards + filter badges update in one round trip.
    return {"enquiry": enquiry, "summary": repo.summary_counts()}
