"""Spending categories — both system-wide defaults and user-defined."""

from django.conf import settings
from django.db import models

# Name of the catch-all category every install is guaranteed to have.
OTHER_CATEGORY_NAME = 'Other'


class Category(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, blank=True, default='')
    color_hex = models.CharField(max_length=7, blank=True, default='')
    # Global categories are seeded defaults shared by everyone; user
    # categories belong to a single user.
    is_global = models.BooleanField(default=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='categories',
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'categories'
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'name'],
                name='uniq_user_category_name',
            ),
        ]

    def __str__(self):
        scope = 'global' if self.is_global else f'user:{self.user_id}'
        return f'{self.name} ({scope})'
