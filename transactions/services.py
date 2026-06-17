"""Business logic for transactions."""

from django.utils import timezone

from budgets.services import BudgetService
from merchant_mappings.services import MerchantMappingService
from transactions.repositories import TransactionRepository


class TransactionService:
    repository = TransactionRepository

    @classmethod
    def list_for_user(cls, user, filters=None):
        return cls.repository.for_user(user, filters=filters or {})

    @classmethod
    def create_transaction(
        cls,
        user,
        amount,
        transaction_type,
        merchant='',
        description='',
        category=None,
        source='manual',
        balance=None,
        raw_sms='',
        occurred_at=None,
        merchant_name=None,
    ):
        # merchant_name is the frontend alias for merchant
        if merchant_name is not None:
            merchant = merchant_name

        # raw_sms is a non-nullable text column; the frontend may send null
        raw_sms = raw_sms or ''

        if category is None and merchant:
            category = MerchantMappingService.resolve_category(user=user, merchant=merchant)

        transaction = cls.repository.create(
            user=user,
            amount=amount,
            transaction_type=transaction_type,
            merchant=merchant,
            description=description,
            category=category,
            source=source,
            balance=balance,
            raw_sms=raw_sms,
            occurred_at=occurred_at or timezone.now(),
        )

        BudgetService.check_after_transaction(transaction)
        return transaction

    @classmethod
    def update_transaction(cls, user, transaction_id, **fields):
        return cls.repository.update(user=user, transaction_id=transaction_id, **fields)

    @classmethod
    def delete_transaction(cls, user, transaction_id):
        return cls.repository.delete(user=user, transaction_id=transaction_id)

    @classmethod
    def bulk_sync(cls, user, transactions_data):
        created = 0
        skipped = 0
        for data in transactions_data:
            sms_fingerprint = data.get('raw_sms', '')
            if sms_fingerprint and cls.repository.exists_by_fingerprint(user, sms_fingerprint):
                skipped += 1
                continue
            cls.create_transaction(user=user, **data)
            created += 1
        return {'created': created, 'skipped': skipped}
