from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response


class ProductPageNumberPagination(PageNumberPagination):
    """
    상품 목록 페이지네이션

    - ?page=N        : N번째 페이지 (기본 1)
    - ?page_size=M   : 한 페이지에 M개 (기본 3, 최대 50)
    """

    page_size = 3
    page_size_query_param = "page_size"
    max_page_size = 50

    def get_paginated_response(self, data):
        return Response({
            "count": self.page.paginator.count,  # 전체 상품 개수
            "next": self.get_next_link(),         # 다음 페이지 URL (없으면 null)
            "previous": self.get_previous_link(), # 이전 페이지 URL (없으면 null)
            "results": data,                      # 현재 페이지 데이터
        })
