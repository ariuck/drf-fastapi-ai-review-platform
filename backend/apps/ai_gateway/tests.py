from rest_framework import status
from rest_framework.test import APITestCase


class SentimentGatewayTests(APITestCase):
    def test_valid_request_is_accepted(self):
        res = self.client.post("/ai/sentiment/", {"text": "배송이 빠르고 품질도 좋았습니다."}, format="json")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["text"], "배송이 빠르고 품질도 좋았습니다.")

    def test_missing_text_returns_400(self):
        res = self.client.post("/ai/sentiment/", {}, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("text", res.data)
