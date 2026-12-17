from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken


class AuthedTestCase(APITestCase):
    """Creates two users; self.client is logged in as user1."""

    def setUp(self):
        User = get_user_model()
        self.user1 = User.objects.create_user("u1@x.com", "Str0ngPass!9", name="User One")
        self.user2 = User.objects.create_user("u2@x.com", "Str0ngPass!9", name="User Two")
        self.login(self.user1)

    def login(self, user):
        token = RefreshToken.for_user(user).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
