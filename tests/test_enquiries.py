"""API tests: enquiries, summary counts, status filter and team login.

Run:  python -m unittest discover -s tests -v
"""

import os
import sqlite3
import tempfile
import unittest

from app import create_app
from app.config import TestConfig

VALID = {
    "name": "Ayesha Khan",
    "email": "ayesha@example.com",
    "service": "Web Development",
    "message": "We need a company website with a contact page.",
}


class EnquiryApiTest(unittest.TestCase):
    def setUp(self):
        # In-memory DB, no seed data: each test builds exactly what it needs.
        self.app = create_app(TestConfig)
        self.client = self.app.test_client()
        self.login()

    # -- team login helpers ------------------------------------------------
    def login(self, username="admin", password="Sovelux@123"):
        return self.client.post(
            "/team/login", data={"username": username, "password": password}
        )

    def csrf_headers(self):
        with self.client.session_transaction() as sess:
            return {"X-CSRF-Token": sess.get("csrf_token", "")}

    def patch_status(self, enquiry_id, status):
        return self.client.patch(
            f"/api/enquiries/{enquiry_id}/status",
            json={"status": status},
            headers=self.csrf_headers(),
        )

    # -- helpers ---------------------------------------------------------
    def create(self, **overrides):
        response = self.client.post("/api/enquiries", json={**VALID, **overrides})
        self.assertEqual(response.status_code, 201, response.get_json())
        return response.get_json()["data"]

    def create_with_status(self, status, **overrides):
        enquiry = self.create(**overrides)
        if status != "New":
            self.patch_status(enquiry["id"], status)
        return enquiry

    def list(self, query=""):
        response = self.client.get(f"/api/enquiries{query}")
        self.assertEqual(response.status_code, 200)
        return response.get_json()["data"]

    # -- creating, validating, searching ---------------------------------
    def test_create_enquiry_starts_as_new(self):
        enquiry = self.create()
        self.assertEqual(enquiry["status"], "New")
        self.assertTrue(enquiry["created_at"])

    def test_validation_errors_are_field_level(self):
        response = self.client.post(
            "/api/enquiries",
            json={"name": "", "email": "not-an-email", "service": "Nope", "message": "hi"},
        )
        self.assertEqual(response.status_code, 422)
        errors = response.get_json()["errors"]
        self.assertEqual(set(errors), {"name", "email", "service", "message"})

    def test_detail_and_missing_enquiry(self):
        enquiry = self.create()
        found = self.client.get(f"/api/enquiries/{enquiry['id']}")
        self.assertEqual(found.get_json()["data"]["name"], VALID["name"])
        self.assertEqual(self.client.get("/api/enquiries/9999").status_code, 404)

    def test_search_by_name_and_service(self):
        self.create()
        self.create(name="Bilal Ahmed", email="bilal@example.com",
                    service="UI/UX Design", message="Please redesign our dashboard UI.")
        self.assertEqual(self.list("?search=bilal")["showing"], 1)
        self.assertEqual(self.list("?search=UI/UX")["showing"], 1)
        self.assertEqual(self.list("?search=nobody")["showing"], 0)

    # -- summary counts ----------------------------------------------------
    def test_summary_counts_every_status_including_zero(self):
        self.create_with_status("New")
        self.create_with_status("New", email="b@example.com")
        self.create_with_status("Closed", email="c@example.com")
        summary = self.client.get("/api/enquiries/summary").get_json()["data"]
        self.assertEqual(summary["total"], 3)
        self.assertEqual(
            summary["by_status"],
            {"New": 2, "In Review": 0, "Contacted": 0, "Closed": 1},
        )

    def test_summary_ignores_active_filter_and_search(self):
        """Cards describe the whole inbox, not the filtered list."""
        self.create_with_status("New")
        self.create_with_status("Closed", email="c@example.com")
        data = self.list("?status=Closed&search=ayesha")
        self.assertEqual(data["showing"], 1)
        self.assertEqual(data["summary"]["total"], 2)
        self.assertEqual(data["summary"]["by_status"]["New"], 1)

    def test_status_change_returns_fresh_summary(self):
        enquiry = self.create()
        response = self.patch_status(enquiry["id"], "Contacted")
        data = response.get_json()["data"]
        self.assertEqual(data["enquiry"]["status"], "Contacted")
        self.assertEqual(data["summary"]["by_status"]["New"], 0)
        self.assertEqual(data["summary"]["by_status"]["Contacted"], 1)

    # -- status filter ------------------------------------------------------
    def test_filter_by_each_status(self):
        for i, status in enumerate(["New", "In Review", "Contacted", "Closed"]):
            self.create_with_status(status, email=f"user{i}@example.com")
        for status in ["New", "In Review", "Contacted", "Closed"]:
            data = self.list(f"?status={status.replace(' ', '%20')}")
            self.assertEqual(data["showing"], 1, status)
            self.assertEqual(data["items"][0]["status"], status)
            self.assertEqual(data["filters"]["status"], status)

    def test_all_and_unknown_filter_show_everything(self):
        self.create()
        self.create_with_status("Closed", email="c@example.com")
        self.assertEqual(self.list("?status=All")["showing"], 2)
        data = self.list("?status=Banana")
        self.assertEqual(data["showing"], 2)
        self.assertEqual(data["filters"]["status"], "All")

    def test_filter_combines_with_search(self):
        self.create_with_status("New", name="Ayesha Khan")
        self.create_with_status("Closed", name="Ayesha Noor", email="n@example.com")
        data = self.list("?status=New&search=ayesha")
        self.assertEqual(data["showing"], 1)
        self.assertEqual(data["items"][0]["name"], "Ayesha Khan")

    def test_invalid_status_change_is_rejected(self):
        enquiry = self.create()
        response = self.patch_status(enquiry["id"], "Done")
        self.assertEqual(response.status_code, 422)

    # -- team login / dashboard protection ---------------------------------
    def test_dashboard_and_api_require_team_login(self):
        self.client.post("/team/logout", data={"csrf_token": self.csrf_headers()["X-CSRF-Token"]})
        response = self.client.get("/dashboard")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/team/login", response.headers["Location"])
        self.assertEqual(self.client.get("/api/enquiries").status_code, 401)
        self.assertEqual(self.client.get("/api/enquiries/summary").status_code, 401)
        self.assertEqual(self.client.get("/api/enquiries/1").status_code, 401)
        # ...but the public can still submit an enquiry.
        self.assertEqual(self.client.post("/api/enquiries", json=VALID).status_code, 201)

    def test_wrong_password_is_rejected(self):
        self.client.post("/team/logout", data={"csrf_token": self.csrf_headers()["X-CSRF-Token"]})
        response = self.login(password="wrong-password")
        self.assertIn(b"Incorrect username or password", response.data)
        self.assertEqual(self.client.get("/api/enquiries").status_code, 401)

    def test_status_change_requires_csrf_token(self):
        enquiry = self.create()
        response = self.client.patch(
            f"/api/enquiries/{enquiry['id']}/status", json={"status": "Closed"}
        )
        self.assertEqual(response.status_code, 403)

    # -- pages -------------------------------------------------------------
    def test_pages_render_filter_buttons_and_summary_cards(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        html = self.client.get("/dashboard").get_data(as_text=True)
        for label in ["All", "New", "In Review", "Contacted", "Closed"]:
            self.assertIn(f'data-filter="{label}"', html)
        self.assertIn("Total Enquiries", html)
        self.assertIn("sovelux-logo-mark.jpg", html)  # official Sovelux logo
        self.assertEqual(html.count('id="search"'), 1)  # one filter box only


if __name__ == "__main__":
    unittest.main()


class ExistingDatabaseTest(unittest.TestCase):
    """An older database (no updated_at column) must keep working."""

    def test_old_database_is_migrated_without_losing_rows(self):
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        try:
            conn = sqlite3.connect(path)
            conn.execute(
                "CREATE TABLE enquiries (id INTEGER PRIMARY KEY AUTOINCREMENT,"
                " name TEXT NOT NULL, email TEXT NOT NULL, service TEXT NOT NULL,"
                " message TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'New',"
                " created_at TEXT NOT NULL)"
            )
            conn.execute(
                "INSERT INTO enquiries (name, email, service, message, status, created_at)"
                " VALUES ('Ali Raza', 'ali@example.com', 'Web Development',"
                " 'I need a website for my shop.', 'New', '2026-12-20 10:00')"
            )
            conn.commit(); conn.close()

            class OldDbConfig(TestConfig):
                DATABASE = path
                SEED_SAMPLE_DATA = True

            client = create_app(OldDbConfig).test_client()
            client.post("/team/login",
                        data={"username": "admin", "password": "Sovelux@123"})
            data = client.get("/api/enquiries").get_json()["data"]
            self.assertEqual(data["summary"]["total"], 1)  # old row kept, no reseed
            self.assertEqual(data["items"][0]["name"], "Ali Raza")
            # New enquiries can still be saved into the migrated database.
            self.assertEqual(
                client.post("/api/enquiries", json=VALID).status_code, 201
            )
        finally:
            os.unlink(path)
