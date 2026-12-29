"""Team authentication for the dashboard.

Real-use rules implemented here:
- Only a logged-in team member can open /dashboard or read/change enquiries
  through the API. The public can only *submit* an enquiry.
- The password is never stored in plain text: config holds a Werkzeug hash
  (set TEAM_PASSWORD_HASH in the environment; see scripts/hash_password.py).
- Sessions are server-signed cookies (HttpOnly + SameSite=Lax, Secure behind
  HTTPS), expire after a few hours, and state-changing team requests need a
  CSRF token.
- Repeated failed logins are locked out briefly to slow password guessing.
  (In-memory counter: fine for one process; a multi-server deployment should
  move this to a shared store such as Redis.)
"""

import hmac
import secrets
import time
from functools import wraps

from flask import current_app, jsonify, redirect, request, session, url_for
from werkzeug.security import check_password_hash

# (username, ip) -> [failed_count, locked_until_epoch]
_failed_logins: dict[tuple[str, str], list] = {}


def current_user() -> str | None:
    return session.get("team_user")


def is_logged_in() -> bool:
    return bool(current_user())


def csrf_token() -> str:
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


def valid_csrf(token: str | None) -> bool:
    expected = session.get("csrf_token", "")
    return bool(token) and hmac.compare_digest(token, expected)


def _lock_key(username: str) -> tuple[str, str]:
    return (username.lower(), request.remote_addr or "unknown")


def login_locked(username: str) -> bool:
    record = _failed_logins.get(_lock_key(username))
    return bool(record and record[1] > time.time())


def verify_credentials(username: str, password: str) -> bool:
    """Check username (constant-time) and password hash; track failures."""
    expected_user = current_app.config["TEAM_USERNAME"]
    password_hash = current_app.config["TEAM_PASSWORD_HASH"]
    user_ok = hmac.compare_digest(username.strip().lower(), expected_user.lower())
    # Always run the hash check so timing does not reveal which part failed.
    password_ok = check_password_hash(password_hash, password)
    if user_ok and password_ok:
        _failed_logins.pop(_lock_key(username), None)
        return True

    key = _lock_key(username)
    record = _failed_logins.setdefault(key, [0, 0])
    record[0] += 1
    if record[0] >= current_app.config["LOGIN_MAX_ATTEMPTS"]:
        record[1] = time.time() + current_app.config["LOGIN_LOCKOUT_SECONDS"]
        record[0] = 0
    return False


def log_in(username: str) -> None:
    session.clear()  # prevent session fixation
    session["team_user"] = username
    session.permanent = True
    csrf_token()


def log_out() -> None:
    session.clear()


def login_required(view):
    """Page guard: send visitors to the team login, remembering the target."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not is_logged_in():
            return redirect(url_for("pages.team_login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def api_login_required(view):
    """API guard: JSON 401 instead of a redirect."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not is_logged_in():
            return jsonify(
                {"success": False, "message": "Please log in as a team member."}
            ), 401
        return view(*args, **kwargs)

    return wrapped


def csrf_protected(view):
    """Require the session CSRF token on state-changing team API calls."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not valid_csrf(request.headers.get("X-CSRF-Token")):
            return jsonify(
                {"success": False, "message": "Your session expired. Please reload the page."}
            ), 403
        return view(*args, **kwargs)

    return wrapped
