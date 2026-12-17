from core.testutils import AuthedTestCase

DOCTOR = {"name": "Meera Shah", "specialization": "cardiology", "email": "meera@hosp.com"}


class DoctorTests(AuthedTestCase):
    def test_crud_and_shared_read(self):
        r = self.client.post("/api/doctors/", DOCTOR)
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["specialization"], "Cardiology")
        did = r.data["id"]

        self.login(self.user2)  # other users can see all doctors...
        self.assertEqual(self.client.get("/api/doctors/").data["count"], 1)
        self.assertEqual(self.client.get(f"/api/doctors/{did}/").status_code, 200)
        # ...but cannot modify someone else's
        self.assertEqual(self.client.put(f"/api/doctors/{did}/", DOCTOR).status_code, 403)
        self.assertEqual(self.client.delete(f"/api/doctors/{did}/").status_code, 403)

        self.login(self.user1)
        r = self.client.put(f"/api/doctors/{did}/", {**DOCTOR, "experience_years": 12})
        self.assertEqual(r.data["experience_years"], 12)
        self.assertEqual(self.client.get("/api/doctors/?specialization=CARDIOLOGY").data["count"], 1)
        self.assertEqual(self.client.delete(f"/api/doctors/{did}/").status_code, 204)

    def test_duplicate_email(self):
        self.client.post("/api/doctors/", DOCTOR)
        r = self.client.post("/api/doctors/", DOCTOR)
        self.assertEqual(r.status_code, 400)
        self.assertIn("email", r.data["errors"])
