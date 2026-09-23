import logging

from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.shared.exceptions import DomainError
from apps.users.serializers import UserResponseSerializer

from .serializers import EmailTokenObtainPairSerializer, RegisterRequestSerializer

logger = logging.getLogger("movie_rental")


class RefreshRequestSerializer(serializers.Serializer):
    refresh = serializers.CharField()


class TokenPairResponseSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField(required=False)


class RegisterView(APIView):
    """POST /api/auth/register/ — public customer self-registration."""

    permission_classes = [AllowAny]

    @extend_schema(request=RegisterRequestSerializer, responses={201: UserResponseSerializer})
    def post(self, request):
        serializer = RegisterRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        logger.info("New customer registered: user_id=%s", user.id)
        return Response(UserResponseSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    """POST /api/auth/login/ — returns {access, refresh} with role embedded in the token."""

    permission_classes = [AllowAny]
    serializer_class = EmailTokenObtainPairSerializer


class RefreshView(APIView):
    """
    POST /api/auth/refresh/ — exchanges a valid refresh token for a new
    access token. Old refresh token is rotated + blacklisted (see
    SIMPLE_JWT.ROTATE_REFRESH_TOKENS / BLACKLIST_AFTER_ROTATION).
    """

    permission_classes = [AllowAny]

    @extend_schema(request=RefreshRequestSerializer, responses={200: TokenPairResponseSerializer})
    def post(self, request):
        raw_refresh = request.data.get("refresh")
        if not raw_refresh:
            raise DomainError("Refresh token is required.", code="REFRESH_TOKEN_MISSING")
        try:
            refresh = RefreshToken(raw_refresh)
            data = {"access": str(refresh.access_token)}
            if getattr(refresh, "access_token", None) is not None:
                # ROTATE_REFRESH_TOKENS is on, so also hand back a fresh refresh token.
                data["refresh"] = str(refresh)
        except TokenError as exc:
            raise DomainError("Refresh token is invalid or expired.", code="REFRESH_TOKEN_INVALID") from exc
        return Response(data, status=status.HTTP_200_OK)


class LogoutView(APIView):
    """POST /api/auth/logout/ — blacklists the given refresh token so it can't be reused."""

    permission_classes = [IsAuthenticated]

    @extend_schema(request=RefreshRequestSerializer, responses={204: OpenApiResponse(description="Logged out")})
    def post(self, request):
        raw_refresh = request.data.get("refresh")
        if not raw_refresh:
            raise DomainError("Refresh token is required.", code="REFRESH_TOKEN_MISSING")
        try:
            RefreshToken(raw_refresh).blacklist()
        except TokenError as exc:
            raise DomainError("Refresh token is invalid or already expired.", code="REFRESH_TOKEN_INVALID") from exc
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    """GET /api/auth/me/ — returns the authenticated user's own safe profile."""

    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: UserResponseSerializer})
    def get(self, request):
        return Response(UserResponseSerializer(request.user).data)
