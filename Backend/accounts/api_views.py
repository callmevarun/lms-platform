from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import CustomTokenObtainPairSerializer, RegisterSerializer


class RegisterView(APIView):
    """
    POST /api/auth/register/
    Creates a new user, then immediately issues tokens -- same response
    shape as login (access, refresh, user). This means the frontend can
    treat "just registered" and "just logged in" identically, without a
    separate code path just for what happens right after signup.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Reuse the exact same token-building logic as login (get_token
        # embeds role/username in the JWT payload too, same as login does).
        token = CustomTokenObtainPairSerializer.get_token(user)
        return Response(
            {
                "refresh": str(token),
                "access": str(token.access_token),
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "role": user.role,
                    "enrolled_course_ids": [],  # brand new user, nothing yet
                },
            },
            status=status.HTTP_201_CREATED,
        )


class CustomTokenObtainPairView(TokenObtainPairView):
    """POST /api/auth/login/ -- body: {"username": ..., "password": ...}
    Returns {"access": ..., "refresh": ..., "user": {...}}."""
    serializer_class = CustomTokenObtainPairSerializer