from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import SentimentRequestSerializer


class SentimentAnalysisAPIView(APIView):
    """
    AI 감정 분석 요청 API (POST /ai/sentiment/)

    CRUD가 아니라 기능 실행형 API라서 ViewSet 대신 APIView를 사용한다.
    현재는 요청 형식만 검증하고, AI 서버(FastAPI) 연결은 이후 단계에서 붙인다.
    """

    def post(self, request):
        serializer = SentimentRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({
            "message": "AI 분석 요청",
            "text": serializer.validated_data["text"],
        })
