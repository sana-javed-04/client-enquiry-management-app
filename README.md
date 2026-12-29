# Client Enquiry Management App

A full-stack web application for **Sovelux Software House** that lets clients
send project enquiries from a public page, and lets the Sovelux team review,
filter and follow up those enquiries from a password-protected dashboard —
built with the company's navy, gold and cream branding and logo.

**Developed by Sana Javed**

## Overview

Like a real business website, the app has two separate screens:

- **Public page (`/`)** — a client sends an enquiry through the form.
  Clients never see anyone else's enquiries.
- **Team dashboard (`/dashboard`)** — the team logs in, sees summary counts,
  filters enquiries by status, searches them, opens full details and updates
  each enquiry's status as they follow up.

## Screenshots

**Public enquiry page** — where a client sends an enquiry:

![Public enquiry page](docs/screenshots/public-page.png)

**Team login** — the dashboard is protected, so only the Sovelux team can
open it:

![Team login](docs/screenshots/team-login.png)

**Team dashboard** — where the Sovelux team reviews and manages enquiries,
with summary counts and status filter buttons:

![Team dashboard](docs/screenshots/team-dashboard.png)

## Features

- Public enquiry form with name, email, service of interest and message,
  with clear labels and helpful validation on both the frontend and backend
- Enquiries saved through the backend into a SQLite database, with a success
  message on save and useful, field-level error messages on failure
- **Summary count cards** at the top of the dashboard — Total, New,
  In Review, Contacted and Closed — calculated from the saved data
- **Status filter buttons** (All, New, In Review, Contacted, Closed) with
  live count badges, inside one filter box together with search by name,
  email or service and a service filter — all filters combine
- Enquiry list showing name, selected service, submission date and status;
  click any enquiry to view its full details and change its status
- **Team login** protecting the dashboard and the enquiry API: hashed
  password, HttpOnly session cookie with expiry, CSRF protection, lockout
  after repeated failed logins, and a logout button
- Responsive design — works on mobile and desktop, keyboard accessible
- Fictional sample enquiries are added automatically the first time the
  app runs, so the dashboard is never empty on a first look

Payments and email automation are intentionally out of scope for this
version. A single shared team login protects the dashboard; the structure
is ready to grow into per-staff accounts with roles.

## Technologies

| Part | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript (ES modules, no build step) |
| Backend | Python with Flask (JSON API + page routes) |
| Database | SQLite |

Flask serves both the frontend pages and the backend API from one process,
so there is only one command to run — no separate frontend server is needed.

## Getting Started

### Prerequisites

- Python 3 — <https://www.python.org/downloads/> (tick
  **"Add python.exe to PATH"** on Windows)
- Visual Studio Code with the Python extension (recommended)

### Run locally

```powershell
git clone <repository-url>
cd client-enquiry-app
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

On macOS/Linux use `python3` and `source .venv/bin/activate` instead.

Then open:

- Public enquiry page — <http://127.0.0.1:5000>
- Team dashboard — <http://127.0.0.1:5000/dashboard> (login required)

Default team login for local development:

| Username | Password |
|---|---|
| `admin` | `Sovelux@123` |

> Change the password before deploying: run `python scripts/hash_password.py`
> and set `TEAM_USERNAME` / `TEAM_PASSWORD_HASH` in your environment
> (see `.env.example`).

Stop the app with **Ctrl + C**, or press **F5** in VS Code to run it with the
included launch configuration.

### Common problems

| Problem | Solution |
|---|---|
| `python` is not recognized | Reinstall Python with "Add python.exe to PATH", then restart VS Code. |
| PowerShell blocks `activate` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use `.venv\Scripts\python.exe run.py`. |
| `ModuleNotFoundError: flask` | Activate `.venv`, then `pip install -r requirements.txt`. |
| Port 5000 already in use | Stop the other copy with Ctrl + C, or set `PORT=5001`. |
| Want a fresh database | Delete `instance/enquiries.db` and run again. Set `SEED_SAMPLE_DATA=0` to start empty. |

## Running the Tests

```powershell
python -m unittest discover -s tests -v
```

The test suite covers creating and validating enquiries, search, summary
counts, filtering by every status, status changes, and dashboard protection
(login redirect, API returns 401 when logged out, wrong password rejected,
CSRF required).

## Project Structure

The code is split into small, single-purpose files so it stays manageable
and reusable:

```
client-enquiry-app/
├── run.py                        # Entry point: python run.py
├── requirements.txt              # Flask
├── README.md
├── .env.example                  # Environment settings (team login, etc.)
├── docs/screenshots/             # Screenshots shown in this README
├── scripts/
│   └── hash_password.py          # Generate a new team password hash
├── app/
│   ├── __init__.py               # Application factory (create_app)
│   ├── auth.py                   # Team login, session, CSRF, lockout
│   ├── config.py                 # Settings (database, team login, cookies)
│   ├── constants.py              # Brand, services, statuses — defined once
│   ├── db.py                     # SQLite connection, schema, sample data
│   ├── routes/
│   │   ├── pages.py              # Public page, team login, dashboard
│   │   └── api.py                # JSON API (thin: parse → service → respond)
│   ├── services/
│   │   └── enquiry_service.py    # Business rules
│   ├── repositories/
│   │   └── enquiry_repository.py # All SQL in one place
│   ├── utils/
│   │   └── validation.py         # Friendly field-level validation
│   ├── templates/
│   │   ├── base.html · index.html · login.html · dashboard.html
│   │   └── components/           # Header, form, summary cards, list, modal
│   └── static/
│       ├── images/               # Sovelux logo
│       ├── css/                  # base (brand tokens) · components · layout
│       └── js/                   # api · utils · ui · enquiry-form · dashboard
├── tests/
│   └── test_enquiries.py         # Automated tests
└── instance/
    └── enquiries.db              # Created automatically on first run
```

### Design decisions

- **Constants defined once:** services and statuses live only in
  `app/constants.py`. The form options, validation, summary cards and status
  filter buttons are all generated from those lists, so they never drift apart.
- **Layered backend:** routes only handle HTTP, services hold the business
  rules, and the repository holds all SQL — changing the database later means
  editing one file.
- **Counts you can trust:** summary counts are calculated by the backend from
  all saved enquiries, so they stay correct even while a filter or search is
  active. A status change returns fresh counts in the same response.
- **One API response shape:** every reply is
  `{"success": true, "data": ..., "message": "..."}`, giving the frontend a
  single success/error path.
- **Reusable for another business:** change the brand and services in
  `app/constants.py`, the colours in `app/static/css/base.css`, and the logo
  in `app/static/images/`.

## API Reference

| Method | Route | Access | Description |
|---|---|---|---|
| GET | `/` | Public | Enquiry form page |
| GET | `/team/login` | Public | Team login page |
| POST | `/team/logout` | Team | Log out |
| GET | `/dashboard` | Team | Dashboard with summary counts and status filters |
| POST | `/api/enquiries` | Public | Save a new enquiry (starts as `New`) |
| GET | `/api/enquiries?search=&status=&service=` | Team | Filtered list plus summary counts |
| GET | `/api/enquiries/summary` | Team | Summary counts only |
| GET | `/api/enquiries/<id>` | Team | Full details of one enquiry |
| PATCH | `/api/enquiries/<id>/status` | Team + CSRF | Change status; returns fresh counts |
| GET | `/api/health` | Public | Health check |

## Future Improvements

- Individual staff accounts with roles (admin / support)
- Email notification to the team when a new enquiry arrives
- Pagination and export (CSV) for large enquiry volumes
- Deployment behind HTTPS with a production WSGI server
