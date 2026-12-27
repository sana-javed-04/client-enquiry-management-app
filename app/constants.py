"""Shared values used by the backend and the page templates.

Keeping these lists in one place makes the app easy to reuse for another
business: change the services here and the form, filters and validation
all update together.
"""

SERVICES = [
    "Web Development",
    "Mobile App Development",
    "UI/UX Design",
    "Software Development",
    "Other",
]

STATUSES = ["New", "In Review", "Contacted", "Closed"]
