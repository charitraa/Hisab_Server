"""Data-access layer for transactions."""

from django.db.models import Sum

from transactions.models import Transaction, TransactionType


class TransactionRepository:

    @staticmethod
    def create(**fields):
        return Transaction.objects.create(**fields)

    @staticmethod
    def for_user(user):
        return Transaction.objects.filter(user=user)

    @staticmethod
    def spent_total(user, since, category=None):
        """Sum of debit transactions for a user since ``since``.

        When ``category`` is given the sum is scoped to that category, otherwise
        it covers all of the user's spending (used for overall budgets).
        """
        qs = Transaction.objects.filter(
            user=user,
            transaction_type=TransactionType.DEBIT,
            occurred_at__gte=since,
        )
        if category is not None:
            qs = qs.filter(category=category)
        return qs.aggregate(total=Sum('amount'))['total'] or 0
