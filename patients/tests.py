from core.testutils import AuthedTestCase

PATIENT = {"name": "Ravi Kumar", "age": 42, "gender": "M", "phone": "+919876543210"}


class PatientTests(AuthedTestCase):
    def test_requires_auth(self):
        self.client.credentials()
        self.assertEqual(self.client.get("/api/patients/").status_code, 401)

    def test_crud(self):
        r = self.client.post("/api/patients/", PATIENT)
        self.assertEqual(r.status_code, 201, r.data)
        pid = r.data["id"]
        self.assertEqual(r.data["created_by"], "u1@x.com")

        self.assertEqual(self.client.get("/api/patients/").data["count"], 1)
        self.assertEqual(self.client.get(f"/api/patients/{pid}/").data["name"], "Ravi Kumar")

        r = self.client.put(f"/api/patients/{pid}/", {**PATIENT, "age": 43})
        self.assertEqual(r.data["age"], 43)

        self.assertEqual(self.client.delete(f"/api/patients/{pid}/").status_code, 204)
        self.assertEqual(self.client.get(f"/api/patients/{pid}/").status_code, 404)

    def test_isolation_between_users(self):
        pid = self.client.post("/api/patients/", PATIENT).data["id"]
        self.login(self.user2)
        self.assertEqual(self.client.get("/api/patients/").data["count"], 0)
        self.assertEqual(self.client.get(f"/api/patients/{pid}/").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/patients/{pid}/").status_code, 404)

    def test_validation(self):
        r = self.client.post("/api/patients/", {"name": "X", "age": 200, "gender": "Z", "phone": "abc"})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(set(r.data["errors"]), {"name", "age", "gender", "phone"})
