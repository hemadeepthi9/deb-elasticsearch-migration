import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from backend.apps.deb_user.models.deb_user_model import DebUser
from backend.apps.deb_user.utils.jwt_utils import generate_tokens
from backend.helper.custom_permission import ApiKeyPermission


class CustomJWTAuthentication(BaseAuthentication):
    """
    Custom JWT authentication for DebUser.
    """

    def authenticate(self, request):
        auth = request.headers.get("Authorization")
        if not auth or not auth.startswith("Bearer "):
            return None

        token = auth.split(" ")[1]

        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            # Add hint to frontend for refresh
            raise AuthenticationFailed({"detail": "Token expired", "refresh_required": True})
        except jwt.InvalidTokenError:
            raise AuthenticationFailed("Invalid token")

        user_id = payload.get("user_id")
        if not user_id:
            raise AuthenticationFailed("Invalid token payload")

        try:
            user = DebUser.objects.get(id=user_id)
        except DebUser.DoesNotExist:
            raise AuthenticationFailed("User not found")

        return (user, None)


class JWTRefreshController(APIView):
    permission_classes = (ApiKeyPermission,)

    def post(self, request, version):
        
        token = request.headers.get("Authorization")
        if not token or not token.startswith("Bearer "):
            return Response({"error": "Refresh token required"}, status=status.HTTP_400_BAD_REQUEST)

        token = token.split(" ")[1]

        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return Response({"error": "Refresh token expired"}, status=status.HTTP_401_UNAUTHORIZED)
        except jwt.InvalidTokenError:
            return Response({"error": "Invalid refresh token"}, status=status.HTTP_401_UNAUTHORIZED)

        if payload.get("type") != "refresh":
            return Response({"error": "Invalid token type"}, status=status.HTTP_401_UNAUTHORIZED)

        try:
            user = DebUser.objects.get(id=payload["user_id"])
        except DebUser.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        access_token, refresh_token = generate_tokens(user)

        return Response({
            "access": access_token,
            "refresh": refresh_token
        }, status=status.HTTP_200_OK)
