from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from .models import ReviewBookmark, ReviewComment, ReviewLike, ReviewReport
from .serializers import (
    ReviewBookmarkSerializer,
    ReviewCommentSerializer,
    ReviewLikeSerializer,
    ReviewReportSerializer,
)


class ListCreateViewSet(ViewSet):
    """
    리뷰 상호작용 공통 API (현재 단계: 목록 조회 + 생성)

    - list   : GET  /interactions/<이름>/
    - create : POST /interactions/<이름>/

    흐름: 요청 → ViewSet → Serializer 검증 → DB 저장/조회 → Response
    """

    model = None
    serializer_class = None

    def list(self, request):
        objects = self.model.objects.all().order_by("-id")
        serializer = self.serializer_class(objects, many=True)
        return Response(serializer.data)

    def create(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ReviewLikeViewSet(ListCreateViewSet):
    """리뷰 좋아요 API"""
    model = ReviewLike
    serializer_class = ReviewLikeSerializer


class ReviewBookmarkViewSet(ListCreateViewSet):
    """리뷰 북마크 API"""
    model = ReviewBookmark
    serializer_class = ReviewBookmarkSerializer


class ReviewCommentViewSet(ListCreateViewSet):
    """리뷰 댓글 API"""
    model = ReviewComment
    serializer_class = ReviewCommentSerializer


class ReviewReportViewSet(ListCreateViewSet):
    """리뷰 신고 API"""
    model = ReviewReport
    serializer_class = ReviewReportSerializer
