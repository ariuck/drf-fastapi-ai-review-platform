from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import IntegrityError
from rest_framework import status
from rest_framework.test import APITestCase

from apps.products.models import Product

from .models import Review, ReviewAI


class ReviewApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="reviewer", password="test-pass-123")
        cls.product = Product.objects.create(name="크림", price=Decimal("10000"))

    def payload(self, **overrides):
        data = {
            "user": self.user.pk,
            "product": self.product.pk,
            "content": "만족스럽습니다.",
            "rating": 5,
            "is_public": True,
        }
        data.update(overrides)
        return data

    def test_create_includes_nested_fields(self):
        res = self.client.post("/reviews/", self.payload(), format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["images"], [])
        self.assertIsNone(res.data["ai_result"])

    def test_create_with_unknown_product_returns_400(self):
        res = self.client.post("/reviews/", self.payload(product=999), format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_includes_ai_result(self):
        review = Review.objects.create(user=self.user, product=self.product, content="좋아요", rating=4)
        ReviewAI.objects.create(review=review, sentiment="positive", confidence=0.93, keywords=["배송"])

        res = self.client.get("/reviews/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data[0]["ai_result"]["sentiment"], "positive")

    def test_update_and_destroy(self):
        review = Review.objects.create(user=self.user, product=self.product, content="보통", rating=3)

        res = self.client.put(f"/reviews/{review.pk}/", self.payload(content="수정", rating=4), format="json")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["rating"], 4)

        res = self.client.delete(f"/reviews/{review.pk}/")
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)


class ReviewModelTests(APITestCase):
    def test_review_ai_is_one_to_one(self):
        user = get_user_model().objects.create_user(username="u", password="test-pass-123")
        product = Product.objects.create(name="p", price=Decimal("1"))
        review = Review.objects.create(user=user, product=product, content="c", rating=5)
        ReviewAI.objects.create(review=review, sentiment="positive", confidence=0.9)

        with self.assertRaises(IntegrityError):
            ReviewAI.objects.create(review=review, sentiment="negative", confidence=0.1)

    def test_deleting_product_cascades_to_reviews(self):
        user = get_user_model().objects.create_user(username="u", password="test-pass-123")
        product = Product.objects.create(name="p", price=Decimal("1"))
        Review.objects.create(user=user, product=product, content="c", rating=5)

        product.delete()
        self.assertFalse(Review.objects.exists())
