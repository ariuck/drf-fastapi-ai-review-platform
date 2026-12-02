from rest_framework import serializers

from .models import ReviewBookmark, ReviewComment, ReviewLike, ReviewReport


class ReviewLikeSerializer(serializers.ModelSerializer):
    """
    좋아요: user + review 검증 (중복 좋아요는 unique_together로 400 응답)
    """

    class Meta:
        model = ReviewLike
        fields = ["id", "user", "review", "created_at"]


class ReviewBookmarkSerializer(serializers.ModelSerializer):
    """
    북마크: user + review 검증
    """

    class Meta:
        model = ReviewBookmark
        fields = ["id", "user", "review", "created_at"]


class ReviewCommentSerializer(serializers.ModelSerializer):
    """
    댓글: user + review + content(필수) 검증
    """

    class Meta:
        model = ReviewComment
        fields = ["id", "user", "review", "content", "created_at"]


class ReviewReportSerializer(serializers.ModelSerializer):
    """
    신고: user + review + reason(필수) 검증
    """

    class Meta:
        model = ReviewReport
        fields = ["id", "user", "review", "reason", "created_at"]
