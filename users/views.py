"""Authentication views — explicit APIView classes."""

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.views import TokenRefreshView

from core.responses import success_response
from users.serializers import LoginSerializer, RegisterSerializer, UserSerializer
from users.services import UserService


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user, tokens = UserService.register(**serializer.validated_data)
        # Flatten the JWT pair into `data` so the client reads access/refresh
        # at the top level: {"data": {"access", "refresh", "user"}}.
        return success_response(
            data={**tokens, 'user': UserSerializer(user).data},
            message='Registration successful.',
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user, tokens = UserService.login(**serializer.validated_data)
        # Flatten the JWT pair into `data` so the client reads access/refresh
        # at the top level: {"data": {"access", "refresh", "user"}}.
        return success_response(
            data={**tokens, 'user': UserSerializer(user).data},
            message='Login successful.',
        )


class RefreshView(TokenRefreshView):
    """Refresh endpoint that returns the standard response envelope."""

    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as exc:
            raise InvalidToken(exc.args[0])

        return success_response(
            data=serializer.validated_data,
            message='Token refreshed.',
        )
