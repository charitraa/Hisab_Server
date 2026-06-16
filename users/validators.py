"""Validation helpers for user fields."""

from django.core.validators import RegexValidator

# Nepali numbers are stored in E.164-ish form: the +977 country code
# followed by a 9- or 10-digit subscriber number (mobile numbers are 10).
PHONE_REGEX = r'^\+977\d{9,10}$'

phone_validator = RegexValidator(
    regex=PHONE_REGEX,
    message="Phone number must start with +977 and be followed by 9-10 digits (e.g. +9779812345678).",
)
