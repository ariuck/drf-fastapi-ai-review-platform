from rest_framework import serializers

from .models import Product


class ProductSerializer(serializers.ModelSerializer):
    """
    제품 CRUD Serializer (입력 검증 + JSON 변환)
    """

    class Meta:
        model = Product
        fields = ["id", "name", "description", "price", "image", "created_at"]
