from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase


class UserApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="alice", email="alice@example.com", password="test-pass-123"
        )

    def test_list_and_retrieve(self):
        res = self.client.get("/accounts/users/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res.data), 1)

        res = self.client.get(f"/accounts/users/{self.user.pk}/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["username"], "alice")

    def test_response_does_not_expose_password(self):
        res = self.client.get(f"/accounts/users/{self.user.pk}/")
        self.assertEqual(set(res.data), {"id", "username", "email", "created_at"})

    def test_missing_user_returns_404(self):
        self.assertEqual(self.client.get("/accounts/users/999/").status_code, status.HTTP_404_NOT_FOUND)
