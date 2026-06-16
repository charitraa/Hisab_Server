"""Serializers for the users app."""

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from users.models import User
from users.validators import phone_validator


class UserSerializer(serializers.ModelSerializer):
    """Public representation of a user."""

    class Meta:
        model = User
        fields = ['id', 'phone_number', 'full_name', 'is_active', 'created_at']
        read_only_fields = fields


class RegisterSerializer(serializers.Serializer):
    phone_number = serializers.CharField(validators=[phone_validator])
    full_name = serializers.CharField(max_length=255)
    password = serializers.CharField(write_only=True, validators=[validate_password])


class LoginSerializer(serializers.Serializer):
    phone_number = serializers.CharField(validators=[phone_validator])
    password = serializers.CharField(write_only=True)
