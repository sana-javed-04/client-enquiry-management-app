"""Page routes: the screens a visitor sees in the browser.

The app has two separate screens, like a real business website:
- "/"          the public page where a client sends an enquiry
- "/dashboard" the team page where staff review and manage enquiries

A client never sees other people's enquiries. (The task does not
require user accounts, so the dashboard has no login; a real
production version would protect it with staff accounts.)
"""

from flask import Blueprint, render_template

from app.constants import SERVICES, STATUSES

pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/")
def home():
    """Public enquiry page for clients."""
    return render_template("index.html", services=SERVICES)


@pages_bp.route("/dashboard")
def dashboard():
    """Team dashboard for reviewing and managing enquiries."""
    return render_template("dashboard.html", services=SERVICES, statuses=STATUSES)
