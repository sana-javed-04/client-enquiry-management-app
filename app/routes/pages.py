"""Page routes: public page, team login, protected team dashboard."""

from urllib.parse import urlparse

from flask import Blueprint, redirect, render_template, request, url_for

from app import auth
from app.constants import BRAND, LIMITS, SERVICES, STATUS_FILTERS, STATUSES

pages_bp = Blueprint("pages", __name__)


def _context(active_page: str) -> dict:
    """Shared template context — constants come from one place only."""
    return {
        "brand": BRAND,
        "services": SERVICES,
        "statuses": STATUSES,
        "status_filters": STATUS_FILTERS,
        "limits": LIMITS,
        "active_page": active_page,
        "team_user": auth.current_user(),
        "csrf_token": auth.csrf_token() if auth.is_logged_in() else "",
    }


def _safe_next(value: str) -> str:
    """Only allow local redirect targets (no open-redirect to other sites)."""
    parsed = urlparse(value or "")
    if parsed.netloc or parsed.scheme or not parsed.path.startswith("/"):
        return url_for("pages.dashboard")
    return value


@pages_bp.get("/")
def index():
    """Public page: clients send an enquiry, they never see the list."""
    return render_template("index.html", **_context("home"))


@pages_bp.route("/team/login", methods=["GET", "POST"])
def team_login():
    """Team-only login. The dashboard is never open to the public."""
    if auth.is_logged_in():
        return redirect(url_for("pages.dashboard"))

    error = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if auth.login_locked(username):
            error = "Too many failed attempts. Please wait a few minutes and try again."
        elif auth.verify_credentials(username, password):
            auth.log_in(username)
            return redirect(_safe_next(request.form.get("next", "")))
        else:
            error = "Incorrect username or password."
    return render_template(
        "login.html",
        error=error,
        next_url=_safe_next(request.args.get("next", "")),
        **_context("login"),
    )


@pages_bp.post("/team/logout")
@auth.login_required
def team_logout():
    if not auth.valid_csrf(request.form.get("csrf_token")):
        return redirect(url_for("pages.dashboard"))
    auth.log_out()
    return redirect(url_for("pages.index"))


@pages_bp.get("/dashboard")
@auth.login_required
def dashboard():
    """Team dashboard: summary counts, status filter buttons, list, details."""
    return render_template("dashboard.html", **_context("dashboard"))
