from rest_framework import status
from rest_framework.test import APITestCase


class AuthTests(APITestCase):
    def test_register_and_login(self):
        r = self.client.post("/api/auth/register/",
                             {"name": "Asha", "email": "Asha@Example.com", "password": "Str0ngPass!9"})
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.data["user"]["email"], "asha@example.com")
        self.assertNotIn("password", r.data["user"])

        r = self.client.post("/api/auth/login/", {"email": "asha@example.com", "password": "Str0ngPass!9"})
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertIn("access", r.data)
        self.assertIn("refresh", r.data)

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {r.data['access']}")
        self.assertEqual(self.client.get("/api/auth/me/").data["name"], "Asha")

    def test_register_validation(self):
        self.client.post("/api/auth/register/", {"name": "A", "email": "a@x.com", "password": "Str0ngPass!9"})
        r = self.client.post("/api/auth/register/", {"name": "B", "email": "A@x.com", "password": "123"})
        self.assertEqual(r.status_code, 400)
        self.assertFalse(r.data["success"])
        self.assertIn("email", r.data["errors"])

    def test_wrong_password(self):
        self.client.post("/api/auth/register/", {"name": "A", "email": "a@x.com", "password": "Str0ngPass!9"})
        r = self.client.post("/api/auth/login/", {"email": "a@x.com", "password": "nope"})
        self.assertEqual(r.status_code, 401)
