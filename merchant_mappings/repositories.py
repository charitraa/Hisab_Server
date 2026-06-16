"""Data-access layer for merchant-category mappings."""

from django.db.models import Q

from merchant_mappings.models import MerchantCategoryMap


class MerchantMappingRepository:

    @staticmethod
    def visible_to_user(user):
        """A user's own overrides plus the global defaults."""
        return MerchantCategoryMap.objects.filter(
            Q(is_global=True) | Q(is_global=False, user=user)
        ).select_related('category')

    @staticmethod
    def user_overrides(user):
        """Only the user's own (non-global) mappings, highest priority first."""
        return MerchantCategoryMap.objects.filter(
            is_global=False, user=user,
        ).select_related('category')

    @staticmethod
    def global_mappings():
        return MerchantCategoryMap.objects.filter(is_global=True).select_related('category')

    @staticmethod
    def get_owned(mapping_id, user):
        return MerchantCategoryMap.objects.filter(
            id=mapping_id, is_global=False, user=user,
        ).first()

    @staticmethod
    def create(**fields):
        return MerchantCategoryMap.objects.create(**fields)

    @staticmethod
    def update(mapping, **fields):
        for field, value in fields.items():
            setattr(mapping, field, value)
        mapping.save()
        return mapping

    @staticmethod
    def delete(mapping):
        mapping.delete()
