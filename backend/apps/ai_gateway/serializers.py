from rest_framework import serializers


class SentimentRequestSerializer(serializers.Serializer):
    """
    AI 감정 분석 요청 형식
    """
    text = serializers.CharField()


class SentimentResponseSerializer(serializers.Serializer):
    """
    AI 감정 분석 응답 형식 (AI 서버 연결 후 사용)
    """
    sentiment = serializers.CharField()
    confidence = serializers.FloatField()
    keywords = serializers.ListField(child=serializers.CharField(), required=False)
