from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from .models import Review
from .serializers import ReviewSerializer


class ReviewViewSet(ViewSet):
    """
    Review CRUD API

    - list     : 리뷰 목록 조회 (GET /reviews/)
    - retrieve : 리뷰 상세 조회 (GET /reviews/{id}/)
    - create   : 리뷰 생성 (POST /reviews/)
    - update   : 리뷰 수정 (PUT /reviews/{id}/)
    - destroy  : 리뷰 삭제 (DELETE /reviews/{id}/)
    """

    def get_queryset(self):
        # images(1:N), ai_result(1:1)를 함께 가져와 N+1 쿼리를 줄인다
        return (
            Review.objects
            .select_related("ai_result")
            .prefetch_related("images")
            .order_by("-id")
        )

    def list(self, request):
        serializer = ReviewSerializer(self.get_queryset(), many=True, context={"request": request})
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        review = get_object_or_404(self.get_queryset(), pk=pk)
        serializer = ReviewSerializer(review, context={"request": request})
        return Response(serializer.data)

    def create(self, request):
        serializer = ReviewSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, pk=None):
        review = get_object_or_404(Review, pk=pk)
        serializer = ReviewSerializer(review, data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def destroy(self, request, pk=None):
        review = get_object_or_404(Review, pk=pk)
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
