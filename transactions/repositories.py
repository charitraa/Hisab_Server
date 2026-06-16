"""Data-access layer for transactions."""

from django.db.models import Sum

from transactions.models import Transaction, TransactionType


class TransactionRepository:

    @staticmethod
    def create(**fields):
        return Transaction.objects.create(**fields)

    @staticmethod
    def for_user(user, filters=None):
        qs = Transaction.objects.filter(user=user)
        if not filters:
            return qs

        if month := filters.get('month'):
            try:
                year, mon = month.split('-')
                qs = qs.filter(occurred_at__year=int(year), occurred_at__month=int(mon))
            except (ValueError, AttributeError):
                pass

        if category_id := filters.get('category_id'):
            qs = qs.filter(category_id=category_id)

        if source := filters.get('source'):
            qs = qs.filter(source=source)

        if txn_type := filters.get('type'):
            qs = qs.filter(transaction_type=txn_type)

        return qs

    @staticmethod
    def get(user, transaction_id):
        return Transaction.objects.filter(user=user, id=transaction_id).first()

    @staticmethod
    def update(user, transaction_id, **fields):
        txn = Transaction.objects.filter(user=user, id=transaction_id).first()
        if txn is None:
            return None
        for key, value in fields.items():
            setattr(txn, key, value)
        txn.save()
        return txn

    @staticmethod
    def delete(user, transaction_id):
        deleted, _ = Transaction.objects.filter(user=user, id=transaction_id).delete()
        return deleted > 0

    @staticmethod
    def exists_by_fingerprint(user, sms_fingerprint):
        return Transaction.objects.filter(user=user, raw_sms=sms_fingerprint).exists()

    @staticmethod
    def spent_total(user, since, category=None):
        qs = Transaction.objects.filter(
            user=user,
            transaction_type=TransactionType.DEBIT,
            occurred_at__gte=since,
        )
        if category is not None:
            qs = qs.filter(category=category)
        return qs.aggregate(total=Sum('amount'))['total'] or 0
