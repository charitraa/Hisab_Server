"""Data-access layer for budgets and alerts."""

from datetime import datetime, time, timedelta

from django.db.models import Q
from django.utils import timezone

from budgets.models import Budget, BudgetAlert, BudgetPeriod


def period_start(period, now=None):
    """Return the datetime marking the start of the current budget period."""
    now = now or timezone.now()
    if period == BudgetPeriod.WEEKLY:
        start_date = now.date() - timedelta(days=now.weekday())  # Monday
    else:  # monthly
        start_date = now.date().replace(day=1)

    start = datetime.combine(start_date, time.min)
    if timezone.is_naive(start):
        start = timezone.make_aware(start, timezone.get_current_timezone())
    return start


class BudgetRepository:

    @staticmethod
    def active_for_user(user):
        return Budget.objects.filter(user=user, is_active=True)

    @staticmethod
    def get_owned(budget_id, user):
        return Budget.objects.filter(id=budget_id, user=user).first()

    @staticmethod
    def active_matching(user, category):
        """Active budgets relevant to a transaction in ``category``.

        Includes the category-specific budget and any overall (null-category)
        budgets the user has set.
        """
        return Budget.objects.filter(
            Q(category=category) | Q(category__isnull=True),
            user=user,
            is_active=True,
        )

    @staticmethod
    def create(**fields):
        return Budget.objects.create(**fields)

    @staticmethod
    def soft_delete(budget):
        budget.is_active = False
        budget.save(update_fields=['is_active'])
        return budget


class BudgetAlertRepository:

    @staticmethod
    def create(budget, current_spent, percentage_used):
        return BudgetAlert.objects.create(
            budget=budget,
            current_spent=current_spent,
            percentage_used=percentage_used,
        )

    @staticmethod
    def unread_for_user(user):
        return BudgetAlert.objects.filter(budget__user=user, is_read=False)

    @staticmethod
    def get_owned(alert_id, user):
        return BudgetAlert.objects.filter(id=alert_id, budget__user=user).first()

    @staticmethod
    def has_alert_since(budget, since):
        return BudgetAlert.objects.filter(budget=budget, triggered_at__gte=since).exists()

    @staticmethod
    def mark_read(alert):
        alert.is_read = True
        alert.save(update_fields=['is_read'])
        return alert
