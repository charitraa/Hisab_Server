"""Business logic for user registration and authentication."""

from django.contrib.auth import authenticate
from rest_framework.exceptions import AuthenticationFailed, ValidationError
from rest_framework_simplejwt.tokens import RefreshToken

from users.repositories import UserRepository


class UserService:
    """Coordinates registration and login flows."""

    repository = UserRepository

    @classmethod
    def register(cls, phone_number, password, full_name):
        if cls.repository.exists_by_phone(phone_number):
            raise ValidationError({'phone_number': 'A user with this phone number already exists.'})

        user = cls.repository.create(
            phone_number=phone_number,
            password=password,
            full_name=full_name,
        )
        tokens = cls.tokens_for_user(user)
        return user, tokens

    @classmethod
    def login(cls, phone_number, password):
        user = authenticate(username=phone_number, password=password)
        if user is None:
            raise AuthenticationFailed('Invalid phone number or password.')
        if not user.is_active:
            raise AuthenticationFailed('This account is inactive.')

        tokens = cls.tokens_for_user(user)
        return user, tokens

    @staticmethod
    def tokens_for_user(user):
        refresh = RefreshToken.for_user(user)
        return {
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }
