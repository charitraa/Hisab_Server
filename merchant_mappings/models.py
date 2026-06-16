"""Mappings from merchant-name patterns to spending categories."""

from django.conf import settings
from django.db import models


class MatchType(models.TextChoices):
    EXACT = 'exact', 'Exact'
    CONTAINS = 'contains', 'Contains'
    STARTSWITH = 'startswith', 'Starts with'


class MerchantCategoryMap(models.Model):
    merchant_pattern = models.CharField(max_length=255)
    category = models.ForeignKey(
        'categories.Category',
        on_delete=models.CASCADE,
        related_name='merchant_mappings',
    )
    # Global mappings are system-wide defaults; non-global mappings are a
    # user's personal override.
    is_global = models.BooleanField(default=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='merchant_mappings',
    )
    match_type = models.CharField(
        max_length=12,
        choices=MatchType.choices,
        default=MatchType.CONTAINS,
    )
    # Higher priority mappings are checked first.
    priority = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'merchant_category_maps'
        ordering = ['-priority', 'merchant_pattern']

    def __str__(self):
        scope = 'global' if self.is_global else f'user:{self.user_id}'
        return f'{self.merchant_pattern} -> {self.category.name} ({scope})'

    def matches(self, merchant):
        """Return True if ``merchant`` matches this mapping's pattern."""
        merchant = (merchant or '').lower()
        pattern = self.merchant_pattern.lower()
        if self.match_type == MatchType.EXACT:
            return merchant == pattern
        if self.match_type == MatchType.STARTSWITH:
            return merchant.startswith(pattern)
        return pattern in merchant  # contains (default)
