"""Budget and budget-alert models."""

from django.conf import settings
from django.db import models


class BudgetPeriod(models.TextChoices):
    MONTHLY = 'monthly', 'Monthly'
    WEEKLY = 'weekly', 'Weekly'


class Budget(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='budgets',
    )
    # A null category means this is an overall budget across all spending.
    category = models.ForeignKey(
        'categories.Category',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='budgets',
    )
    amount_limit = models.DecimalField(max_digits=10, decimal_places=2)
    period = models.CharField(
        max_length=10,
        choices=BudgetPeriod.choices,
        default=BudgetPeriod.MONTHLY,
    )
    alert_at_percentage = models.PositiveIntegerField(default=80)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'budgets'
        ordering = ['-created_at']

    def __str__(self):
        scope = self.category.name if self.category_id else 'Overall'
        return f'{scope} {self.period} budget: {self.amount_limit}'


class BudgetAlert(models.Model):
    budget = models.ForeignKey(
        Budget,
        on_delete=models.CASCADE,
        related_name='alerts',
    )
    triggered_at = models.DateTimeField(auto_now_add=True)
    current_spent = models.DecimalField(max_digits=12, decimal_places=2)
    percentage_used = models.DecimalField(max_digits=6, decimal_places=2)
    is_read = models.BooleanField(default=False)

    class Meta:
        db_table = 'budget_alerts'
        ordering = ['-triggered_at']

    def __str__(self):
        return f'Alert for budget {self.budget_id}: {self.percentage_used}% used'
