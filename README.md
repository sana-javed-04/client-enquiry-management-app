# Client Enquiry Management App

**Domain 03: Full Stack Development — Internship Task, Week 1**
SOVELUX SOFTWARE HOUSE

A full-stack web application for recording and reviewing client enquiries for
Sovelux Software House, using the company's navy, gold and cream brand colours
and logo. Like a real business website, it has two separate screens:

- **Public page (`/`)** — a client sends an enquiry through the form. Clients
  never see anyone else's enquiries.
- **Team dashboard (`/dashboard`)** — the Sovelux team reviews the enquiries,
  searches them, opens full details and changes each enquiry's status.

Made by: **Sana Javed**

## Features

- Two separate screens: a public enquiry page for clients and a team
  dashboard for staff, in Sovelux navy/gold/cream branding with the company logo
- Enquiry form with name, email, service of interest and message, with clear
  labels and helpful validation on both the frontend and the backend
- Enquiries are saved through the backend into a SQLite database
- Success message when an enquiry is saved, and a useful error message if it fails
- Enquiry list showing name, selected service, submission date and current status
- Click any enquiry to view its full details
- Change status: **New**, **In Review**, **Contacted** or **Closed**
- Search by name, email or service, and filter by service and status
- Dashboard counts: Total, New, In Review and Closed
- Responsive design that works on mobile and desktop
- Fictional sample enquiries are added automatically the first time the app runs

User accounts, payments, email automation and admin permissions are intentionally
not included, as the task does not require them. That is why the dashboard has no
login in this version; a real production version would protect `/dashboard` with
staff accounts so only the team can open it.

## Screenshots

**Public enquiry page** — where a client sends an enquiry:

![Public enquiry page](docs/screenshots/public-page.png)

**Team dashboard** — where the Sovelux team reviews and manages enquiries:

![Team dashboard](docs/screenshots/team-dashboard.png)

## Technologies Used

| Part | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript (ES modules) |
| Backend | Python with Flask |
| Database | SQLite |

## How to Run in VS Code (Windows)

### 1. Install the tools (one time only)

- Install **Python 3** from <https://www.python.org/downloads/> and tick
  **"Add python.exe to PATH"** during installation.
- Install **Visual Studio Code** from <https://code.visualstudio.com/>.
- In VS Code, install the **Python extension** by Microsoft (the project will
  also suggest it when you open the folder).

### 2. Open the project folder

1. Unzip `client-enquiry-app.zip`.
2. In VS Code, go to **File → Open Folder...**
3. Select the **`client-enquiry-app`** folder (the folder that contains
   `run.py` and this README), then click **Select Folder**.

### 3. Open the terminal and install Flask

1. In VS Code, go to **Terminal → New Terminal**.
2. Check Python is working:

   ```powershell
   python --version
   ```

3. Create a virtual environment and activate it:

   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```

   After activation, the terminal line starts with `(.venv)`.

4. Install the required package:

   ```powershell
   pip install -r requirements.txt
   ```

### 4. Run the app

```powershell
python run.py
```

When you see `Running on http://127.0.0.1:5000`, open that link in your browser:

```
http://127.0.0.1:5000
```

That is the public enquiry page. To review the enquiries as the team, open
**Team Dashboard** in the top menu, or go directly to:

```
http://127.0.0.1:5000/dashboard
```

To stop the app, click in the terminal and press **Ctrl + C**.

> Tip: you can also press **F5** in VS Code to run the app using the included
> launch configuration (`.vscode/launch.json`).

### Common problems

| Problem | Solution |
|---|---|
| `python` is not recognized | Reinstall Python and tick "Add python.exe to PATH", then restart VS Code. |
| `activate` gives a PowerShell error | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or skip activation and use `.venv\Scripts\python.exe run.py`. |
| `ModuleNotFoundError: No module named 'flask'` | The virtual environment is not active, or step 3.4 was skipped. Activate `.venv` and run `pip install -r requirements.txt` again. |
| Port 5000 is already in use | Another copy of the app is running. Press **Ctrl + C** in that terminal first. |

## How to Run the Tests

```powershell
python -m unittest discover -s tests -v
```

## Project Structure

The code is split into small, single-purpose files so it stays manageable and
reusable:

```
client-enquiry-app/
├── run.py                      # Entry point: python run.py
├── requirements.txt            # Python packages needed (Flask)
├── README.md
├── .vscode/
│   ├── launch.json             # Press F5 in VS Code to run
│   └── extensions.json         # Recommended VS Code extension
├── app/
│   ├── __init__.py             # Application factory (create_app)
│   ├── config.py               # Settings (database path, secret key)
│   ├── constants.py            # Services and statuses, defined once
│   ├── db.py                   # SQLite connection, table creation, sample data
│   ├── routes/
│   │   ├── pages.py            # Page routes: public page + team dashboard
│   │   └── api.py              # JSON API routes used by the frontend
│   ├── services/
│   │   └── enquiry_service.py  # Business rules (validation, status changes)
│   ├── repositories/
│   │   └── enquiry_repository.py  # All SQL queries in one place
│   ├── utils/
│   │   └── validation.py       # Form validation with user-friendly messages
│   ├── templates/
│   │   ├── base.html           # Shared page layout
│   │   ├── index.html          # Public enquiry page (clients)
│   │   ├── dashboard.html      # Team dashboard (staff)
│   │   └── components/         # Reusable page parts (header, form, list, modal)
│   └── static/
│       ├── images/             # Sovelux logo files
│       ├── css/
│       │   ├── base.css        # Colours and design tokens
│       │   ├── components.css  # Cards, buttons, badges, modal, toast
│       │   └── layout.css      # Page layout and responsive rules
│       └── js/
│           ├── api.js          # All backend calls in one place
│           ├── ui.js           # Reusable rendering helpers
│           ├── enquiry-form.js # Public page behaviour (the form)
│           └── dashboard.js    # Dashboard behaviour (list, filters, modal)
├── docs/
│   └── screenshots/            # Screenshots shown in this README
├── tests/
│   └── test_enquiries.py       # Automated API tests
└── instance/
    └── enquiries.db            # Database, created automatically on first run
```

### Why the code is organised this way

- **Routes** only handle HTTP requests and responses.
- **Services** hold the business rules, so they can be reused and tested easily.
- **Repositories** hold all SQL, so changing the database later means editing
  one file.
- **Constants** define services and statuses once; the form, filters and
  validation all use the same lists. To reuse this app for another business,
  change the services in `app/constants.py`, the brand colours in
  `app/static/css/base.css`, and the logo in `app/static/images/`.

## API Routes

All API responses use the same JSON shape:
`{"success": true, "data": ..., "message": "..."}`

| Method | Route | Work |
|---|---|---|
| GET | `/` | Public enquiry page for clients |
| GET | `/dashboard` | Team dashboard for staff |
| GET | `/api/enquiries` | List enquiries (supports `search`, `service`, `status`) with dashboard counts |
| POST | `/api/enquiries` | Save a new enquiry |
| GET | `/api/enquiries/<id>` | Get full details of one enquiry |
| PATCH | `/api/enquiries/<id>/status` | Change an enquiry's status |
