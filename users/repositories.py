"""Data-access layer for the User model."""

from users.models import User


class UserRepository:
    """All ORM access for users lives here."""

    @staticmethod
    def get_by_phone(phone_number):
        return User.objects.filter(phone_number=phone_number).first()

    @staticmethod
    def get_by_id(user_id):
        return User.objects.filter(id=user_id).first()

    @staticmethod
    def exists_by_phone(phone_number):
        return User.objects.filter(phone_number=phone_number).exists()

    @staticmethod
    def create(phone_number, password, full_name):
        return User.objects.create_user(
            phone_number=phone_number,
            password=password,
            full_name=full_name,
        )
