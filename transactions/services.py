"""Business logic for transactions.

This is the orchestration point for a new transaction: it resolves the
merchant's category, persists the row, and then runs the budget check.
"""

from django.utils import timezone

from budgets.services import BudgetService
from merchant_mappings.services import MerchantMappingService
from transactions.repositories import TransactionRepository


class TransactionService:
    repository = TransactionRepository

    @classmethod
    def list_for_user(cls, user):
        return cls.repository.for_user(user)

    @classmethod
    def create_transaction(
        cls,
        user,
        amount,
        transaction_type,
        merchant='',
        category=None,
        balance=None,
        raw_sms='',
        occurred_at=None,
    ):
        # Auto-categorise from the merchant name when no category was supplied.
        if category is None and merchant:
            category = MerchantMappingService.resolve_category(user=user, merchant=merchant)

        transaction = cls.repository.create(
            user=user,
            amount=amount,
            transaction_type=transaction_type,
            merchant=merchant,
            category=category,
            balance=balance,
            raw_sms=raw_sms,
            occurred_at=occurred_at or timezone.now(),
        )

        # Run budget checks synchronously (no Celery yet). Spending only.
        BudgetService.check_after_transaction(transaction)

        return transaction
