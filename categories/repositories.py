"""Data-access layer for categories."""

from django.db.models import Q

from categories.models import OTHER_CATEGORY_NAME, Category


class CategoryRepository:

    @staticmethod
    def for_user(user):
        """Global categories plus the user's own, active only."""
        return Category.objects.filter(
            Q(is_global=True) | Q(user=user),
            is_active=True,
        )

    @staticmethod
    def get_accessible(category_id, user):
        return CategoryRepository.for_user(user).filter(id=category_id).first()

    @staticmethod
    def get_global_other():
        """Return the system-wide 'Other' fallback category, creating it if missing."""
        category, _ = Category.objects.get_or_create(
            name=OTHER_CATEGORY_NAME,
            is_global=True,
            defaults={'icon': 'category'},
        )
        return category

    @staticmethod
    def create(user, **fields):
        return Category.objects.create(user=user, is_global=False, **fields)

    @staticmethod
    def soft_delete(user, category_id):
        """Soft-delete a user-owned category. Returns True if deleted, False if not found."""
        updated = Category.objects.filter(
            id=category_id,
            user=user,
            is_global=False,
            is_active=True,
        ).update(is_active=False)
        return updated > 0
