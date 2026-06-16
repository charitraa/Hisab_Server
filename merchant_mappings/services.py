"""Business logic for merchant-category resolution."""

from categories.services import CategoryService
from merchant_mappings.repositories import MerchantMappingRepository


class MerchantMappingService:
    repository = MerchantMappingRepository

    @classmethod
    def list_for_user(cls, user):
        """The user's own overrides plus global defaults."""
        return cls.repository.visible_to_user(user)

    @classmethod
    def create_override(cls, user, merchant_pattern, category, match_type, priority=0):
        # Users can only ever create personal overrides (never global).
        return cls.repository.create(
            user=user,
            is_global=False,
            merchant_pattern=merchant_pattern,
            category=category,
            match_type=match_type,
            priority=priority,
        )

    @classmethod
    def update_override(cls, mapping, **fields):
        # Guard against a user flipping their override into a global mapping.
        fields.pop('is_global', None)
        fields.pop('user', None)
        return cls.repository.update(mapping, **fields)

    @classmethod
    def delete_override(cls, mapping):
        cls.repository.delete(mapping)

    @classmethod
    def resolve_category(cls, user, merchant):
        """Resolve a merchant name to a category.

        Order of precedence:
          1. The user's own overrides (highest priority first).
          2. Global system mappings (highest priority first).
          3. The 'Other' fallback category.
        """
        if merchant:
            for mapping in cls.repository.user_overrides(user):
                if mapping.matches(merchant):
                    return mapping.category

            for mapping in cls.repository.global_mappings():
                if mapping.matches(merchant):
                    return mapping.category

        return CategoryService.get_other_category()
