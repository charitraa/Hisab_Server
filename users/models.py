"""Custom user model keyed on phone number."""

from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.db import models

from users.managers import UserManager
from users.validators import phone_validator


class User(AbstractBaseUser, PermissionsMixin):
    """A user identified by phone number rather than email/username."""

    phone_number = models.CharField(
        max_length=15,
        unique=True,
        validators=[phone_validator],
        help_text='Phone number in +977XXXXXXXXXX format.',
    )
    full_name = models.CharField(max_length=255)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['full_name']

    class Meta:
        db_table = 'users'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.full_name} ({self.phone_number})'
