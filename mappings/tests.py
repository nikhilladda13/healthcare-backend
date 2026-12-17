from core.testutils import AuthedTestCase


class MappingTests(AuthedTestCase):
    def setUp(self):
        super().setUp()
        self.pid = self.client.post("/api/patients/", {"name": "Ravi", "age": 30, "gender": "M"}).data["id"]
        self.d1 = self.client.post("/api/doctors/", {"name": "Meera", "specialization": "Cardiology", "email": "m@h.com"}).data["id"]
        self.d2 = self.client.post("/api/doctors/", {"name": "John", "specialization": "Neurology", "email": "j@h.com"}).data["id"]

    def test_full_flow(self):
        r = self.client.post("/api/mappings/", {"patient": self.pid, "doctor": self.d1})
        self.assertEqual(r.status_code, 201, r.data)
        mid = r.data["id"]
        self.client.post("/api/mappings/", {"patient": self.pid, "doctor": self.d2})

        self.assertEqual(self.client.get("/api/mappings/").data["count"], 2)

        r = self.client.get(f"/api/mappings/{self.pid}/")
        self.assertEqual(r.data["doctor_count"], 2)

        self.assertEqual(self.client.delete(f"/api/mappings/{mid}/").status_code, 200)
        self.assertEqual(self.client.get(f"/api/mappings/{self.pid}/").data["doctor_count"], 1)

    def test_duplicate_and_bad_ids(self):
        self.client.post("/api/mappings/", {"patient": self.pid, "doctor": self.d1})
        r = self.client.post("/api/mappings/", {"patient": self.pid, "doctor": self.d1})
        self.assertEqual(r.status_code, 400)
        r = self.client.post("/api/mappings/", {"patient": 9999, "doctor": self.d1})
        self.assertEqual(r.status_code, 400)
        self.assertIn("patient", r.data["errors"])

    def test_cannot_map_other_users_patient(self):
        self.login(self.user2)
        r = self.client.post("/api/mappings/", {"patient": self.pid, "doctor": self.d1})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.client.get(f"/api/mappings/{self.pid}/").status_code, 404)
