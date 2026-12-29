"""Input validation with friendly, field-level error messages.

Returns ``(cleaned_data, errors)`` where ``errors`` maps field name to a
message the frontend can show directly under that field.
"""

import re

from app.constants import LIMITS, SERVICES, STATUSES

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _text(payload: dict, field: str) -> str:
    value = payload.get(field, "")
    return value.strip() if isinstance(value, str) else ""


def validate_enquiry(payload) -> tuple[dict, dict]:
    if not isinstance(payload, dict):
        return {}, {"form": "Please fill in the enquiry form."}

    data = {
        "name": _text(payload, "name"),
        "email": _text(payload, "email").lower(),
        "service": _text(payload, "service"),
        "message": _text(payload, "message"),
    }
    errors: dict[str, str] = {}

    if len(data["name"]) < LIMITS["name_min"]:
        errors["name"] = "Please enter your full name."
    elif len(data["name"]) > LIMITS["name_max"]:
        errors["name"] = f"Name must be {LIMITS['name_max']} characters or fewer."

    if not data["email"]:
        errors["email"] = "Please enter your email address."
    elif len(data["email"]) > LIMITS["email_max"] or not EMAIL_RE.match(data["email"]):
        errors["email"] = "Please enter a valid email address, e.g. name@example.com."

    if data["service"] not in SERVICES:
        errors["service"] = "Please choose a service from the list."

    if len(data["message"]) < LIMITS["message_min"]:
        errors["message"] = (
            f"Please tell us a little more "
            f"(at least {LIMITS['message_min']} characters)."
        )
    elif len(data["message"]) > LIMITS["message_max"]:
        errors["message"] = (
            f"Message must be {LIMITS['message_max']} characters or fewer."
        )

    return data, errors


def validate_status(payload) -> tuple[str, dict]:
    status = _text(payload, "status") if isinstance(payload, dict) else ""
    if status not in STATUSES:
        return "", {"status": f"Status must be one of: {', '.join(STATUSES)}."}
    return status, {}
