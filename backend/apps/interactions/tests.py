from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.products.models import Product
from apps.reviews.models import Review

from .models import ReviewComment, ReviewLike


class InteractionApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="fan", password="test-pass-123")
        product = Product.objects.create(name="크림", price=Decimal("10000"))
        cls.review = Review.objects.create(user=cls.user, product=product, content="좋아요", rating=5)

    def base(self, **extra):
        return {"user": self.user.pk, "review": self.review.pk, **extra}

    def test_like_bookmark_comment_report_create(self):
        cases = [
            ("likes", {}),
            ("bookmarks", {}),
            ("comments", {"content": "동의합니다"}),
            ("reports", {"reason": "광고"}),
        ]
        for path, extra in cases:
            with self.subTest(path=path):
                res = self.client.post(f"/interactions/{path}/", self.base(**extra), format="json")
                self.assertEqual(res.status_code, status.HTTP_201_CREATED)

    def test_duplicate_like_returns_400(self):
        ReviewLike.objects.create(user=self.user, review=self.review)
        res = self.client.post("/interactions/likes/", self.base(), format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(ReviewLike.objects.count(), 1)

    def test_comment_requires_content(self):
        res = self.client.post("/interactions/comments/", self.base(), format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("content", res.data)

    def test_list_returns_newest_first(self):
        ReviewComment.objects.create(user=self.user, review=self.review, content="첫 댓글")
        ReviewComment.objects.create(user=self.user, review=self.review, content="두 번째 댓글")

        res = self.client.get("/interactions/comments/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data[0]["content"], "두 번째 댓글")
