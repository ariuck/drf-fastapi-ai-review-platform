from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from .models import Product
from .paginations import ProductPageNumberPagination
from .serializers import ProductSerializer


class ProductViewSet(ViewSet):
    """
    Product CRUD API

    - list     : 상품 목록 조회, 페이지 단위 (GET /products/?page=1&page_size=3)
    - retrieve : 상품 상세 조회 (GET /products/{id}/)
    - create   : 상품 생성 (POST /products/)
    - update   : 상품 수정 (PUT /products/{id}/)
    - destroy  : 상품 삭제 (DELETE /products/{id}/)

    흐름: 요청 → ViewSet → ORM → Serializer → Response
    """

    def list(self, request):
        # 최신순으로 정렬해야 페이지마다 결과가 일정하다
        queryset = Product.objects.all().order_by("-id")

        paginator = ProductPageNumberPagination()
        page = paginator.paginate_queryset(queryset, request)  # 범위 밖 page → 404 "Invalid page."

        serializer = ProductSerializer(page, many=True, context={"request": request})
        return paginator.get_paginated_response(serializer.data)

    def retrieve(self, request, pk=None):
        product = get_object_or_404(Product, pk=pk)
        serializer = ProductSerializer(product, context={"request": request})
        return Response(serializer.data)

    def create(self, request):
        serializer = ProductSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def update(self, request, pk=None):
        product = get_object_or_404(Product, pk=pk)
        serializer = ProductSerializer(product, data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def destroy(self, request, pk=None):
        product = get_object_or_404(Product, pk=pk)
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
