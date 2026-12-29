"""Single source of truth for values shared by backend and frontend.

Reuse guide
-----------
To reuse this app for another business, edit only this file (brand + services),
the colour tokens in ``static/css/base.css`` and the seed data in ``db.py``.
The form, validation, summary cards and status filter buttons are all built
from the lists below, so they stay in sync automatically.
"""

BRAND = {
    "name": "Sovelux",
    "suffix": "Software House",
    "tagline": "Illuminating Ideas Into Reality",
}

SERVICES = [
    "Web Development",
    "Mobile App Development",
    "UI/UX Design",
    "Software Development",
    "Other",
]

# Order matters: this is the order of the filter buttons and summary cards.
STATUSES = ["New", "In Review", "Contacted", "Closed"]

# "All" is a filter value only; it is never stored on an enquiry.
ALL_FILTER = "All"
STATUS_FILTERS = [ALL_FILTER, *STATUSES]

DEFAULT_STATUS = "New"

# Validation limits (also mirrored in the HTML form attributes).
LIMITS = {
    "name_min": 2,
    "name_max": 80,
    "email_max": 120,
    "message_min": 10,
    "message_max": 1000,
}
