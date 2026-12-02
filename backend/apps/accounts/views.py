from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from .models import User
from .serializers import UserSerializer


class UserViewSet(ViewSet):
    """
    User API

    - list     : 전체 사용자 조회 (GET /accounts/users/)
    - retrieve : 특정 사용자 조회 (GET /accounts/users/{id}/)
    """

    def list(self, request):
        users = User.objects.all().order_by("id")
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        user = get_object_or_404(User, pk=pk)
        serializer = UserSerializer(user)
        return Response(serializer.data)
