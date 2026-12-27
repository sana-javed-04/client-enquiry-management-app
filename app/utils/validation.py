"""Input validation for enquiry data.

Returns (clean_data, errors). The frontend shows each error under its
field, so messages are written for the user, not the developer.
"""

import re

from app.constants import SERVICES, STATUSES

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_enquiry(payload):
    payload = payload or {}
    data = {
        "name": str(payload.get("name", "")).strip(),
        "email": str(payload.get("email", "")).strip().lower(),
        "service": str(payload.get("service", "")).strip(),
        "message": str(payload.get("message", "")).strip(),
    }
    errors = {}

    if len(data["name"]) < 2:
        errors["name"] = "Please enter your full name."
    if not EMAIL_PATTERN.match(data["email"]):
        errors["email"] = "Please enter a valid email address, like name@example.com."
    if data["service"] not in SERVICES:
        errors["service"] = "Please select a service."
    if len(data["message"]) < 10:
        errors["message"] = "Please write a short message (at least 10 characters)."

    return data, errors


def validate_status(payload):
    status = str((payload or {}).get("status", "")).strip()
    if status not in STATUSES:
        return None, "Please choose a valid status."
    return status, None
