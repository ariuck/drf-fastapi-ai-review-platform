from rest_framework import serializers

from .models import Review, ReviewAI, ReviewImage


class ReviewImageSerializer(serializers.ModelSerializer):
    """
    리뷰 이미지 (Review와 1:N) — ReviewSerializer 안에서 읽기 전용으로 사용
    """

    class Meta:
        model = ReviewImage
        fields = ["id", "image", "created_at"]


class ReviewAISerializer(serializers.ModelSerializer):
    """
    리뷰 AI 분석 결과 (Review와 1:1) — ReviewSerializer 안에서 읽기 전용으로 사용
    """

    class Meta:
        model = ReviewAI
        fields = ["sentiment", "confidence", "keywords"]


class ReviewSerializer(serializers.ModelSerializer):
    """
    Review CRUD + 관계 데이터 Serializer

    - 입력 검증: user, product, content, rating, is_public
    - 출력: 리뷰 + 이미지 목록(images) + AI 분석 결과(ai_result)
    """

    images = ReviewImageSerializer(many=True, read_only=True)
    ai_result = ReviewAISerializer(read_only=True)

    class Meta:
        model = Review
        fields = [
            "id",
            "user",
            "product",
            "content",
            "rating",
            "is_public",
            "images",
            "ai_result",
            "created_at",
            "updated_at",
        ]
