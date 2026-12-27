"""API tests. Run from the project folder with:

    python -m unittest discover -s tests -v
"""

import tempfile
import unittest
from pathlib import Path

from app import create_app


class EnquiryApiTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        db_path = str(Path(self.tmp.name) / "test.db")
        self.app = create_app({"TESTING": True, "DATABASE_PATH": db_path})
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_public_page_only_shows_the_form(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Send an Enquiry", response.data)
        # Clients must not see other people's enquiries on the public page.
        self.assertNotIn(b"Received Enquiries", response.data)

    def test_dashboard_page_loads(self):
        response = self.client.get("/dashboard")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Team Dashboard", response.data)
        self.assertIn(b"Received Enquiries", response.data)

    def test_sample_enquiries_are_listed(self):
        body = self.client.get("/api/enquiries").get_json()
        self.assertTrue(body["success"])
        self.assertGreaterEqual(len(body["data"]["enquiries"]), 5)
        self.assertEqual(body["data"]["stats"]["total"], len(body["data"]["enquiries"]))

    def test_create_search_and_change_status(self):
        created = self.client.post("/api/enquiries", json={
            "name": "Test User",
            "email": "test.user@example.com",
            "service": "Web Development",
            "message": "I need a website for my business.",
        })
        self.assertEqual(created.status_code, 201)
        enquiry = created.get_json()["data"]
        self.assertEqual(enquiry["status"], "New")

        found = self.client.get("/api/enquiries?search=Test User").get_json()
        self.assertEqual(len(found["data"]["enquiries"]), 1)

        filtered = self.client.get(
            "/api/enquiries?service=Web Development&status=New"
        ).get_json()
        self.assertTrue(all(
            e["service"] == "Web Development" and e["status"] == "New"
            for e in filtered["data"]["enquiries"]
        ))

        detail = self.client.get(f"/api/enquiries/{enquiry['id']}").get_json()
        self.assertEqual(detail["data"]["email"], "test.user@example.com")

        updated = self.client.patch(
            f"/api/enquiries/{enquiry['id']}/status", json={"status": "Contacted"}
        )
        self.assertEqual(updated.get_json()["data"]["status"], "Contacted")

    def test_validation_errors_are_reported_per_field(self):
        response = self.client.post("/api/enquiries", json={
            "name": "", "email": "not-an-email", "service": "", "message": "hi",
        })
        self.assertEqual(response.status_code, 422)
        errors = response.get_json()["errors"]
        self.assertEqual(set(errors), {"name", "email", "service", "message"})

    def test_missing_enquiry_and_bad_status(self):
        self.assertEqual(self.client.get("/api/enquiries/99999").status_code, 404)
        response = self.client.patch("/api/enquiries/1/status", json={"status": "Wrong"})
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
