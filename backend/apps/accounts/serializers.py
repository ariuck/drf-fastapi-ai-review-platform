from rest_framework import serializers

from .models import User


class UserSerializer(serializers.ModelSerializer):
    """
    사용자 조회용 Serializer (비밀번호 등 민감 정보는 내보내지 않음)
    """

    class Meta:
        model = User
        fields = ["id", "username", "email", "created_at"]
