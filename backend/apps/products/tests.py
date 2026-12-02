from decimal import Decimal

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Product


class ProductCrudTests(APITestCase):
    def test_create_returns_201(self):
        res = self.client.post(
            "/products/",
            {"name": "테스트 제품", "description": "설명", "price": "12000.00"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["name"], "테스트 제품")
        self.assertEqual(Product.objects.count(), 1)

    def test_create_without_price_returns_400(self):
        res = self.client.post("/products/", {"name": "가격 없음"}, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("price", res.data)

    def test_retrieve_update_destroy(self):
        product = Product.objects.create(name="원본", price=Decimal("1000"))

        res = self.client.get(f"/products/{product.pk}/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)

        res = self.client.put(
            f"/products/{product.pk}/", {"name": "수정", "price": "1500.00"}, format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["name"], "수정")

        res = self.client.delete(f"/products/{product.pk}/")
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Product.objects.exists())

    def test_missing_product_returns_404(self):
        self.assertEqual(self.client.get("/products/999/").status_code, status.HTTP_404_NOT_FOUND)


class ProductPaginationTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        for n in range(1, 6):
            Product.objects.create(name=f"상품 {n}", price=Decimal(n * 10000))

    def test_first_page_has_three_newest_items(self):
        res = self.client.get("/products/?page=1")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 5)
        self.assertEqual([p["name"] for p in res.data["results"]], ["상품 5", "상품 4", "상품 3"])
        self.assertIsNotNone(res.data["next"])
        self.assertIsNone(res.data["previous"])

    def test_last_page_has_remaining_items(self):
        res = self.client.get("/products/?page=2")
        self.assertEqual(len(res.data["results"]), 2)
        self.assertIsNone(res.data["next"])
        self.assertIsNotNone(res.data["previous"])

    def test_out_of_range_page_returns_404(self):
        self.assertEqual(self.client.get("/products/?page=3").status_code, status.HTTP_404_NOT_FOUND)

    def test_page_size_query_param(self):
        res = self.client.get("/products/?page=1&page_size=2")
        self.assertEqual(len(res.data["results"]), 2)

    def test_page_size_is_capped_at_max(self):
        Product.objects.bulk_create(
            Product(name=f"추가 {n}", price=Decimal("1")) for n in range(60)
        )
        res = self.client.get("/products/?page_size=100")
        self.assertEqual(len(res.data["results"]), 50)
