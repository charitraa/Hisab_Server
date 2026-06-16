"""Financial transactions parsed from SMS or entered manually."""

from django.conf import settings
from django.db import models


class TransactionType(models.TextChoices):
    DEBIT = 'debit', 'Debit'
    CREDIT = 'credit', 'Credit'


class TransactionSource(models.TextChoices):
    MANUAL = 'manual', 'Manual'
    ESEWA = 'esewa', 'eSewa'
    KHALTI = 'khalti', 'Khalti'
    FONEPAY = 'fonepay', 'FonePay'
    BANK_SMS = 'bank_sms', 'Bank SMS'
    UNKNOWN = 'unknown', 'Unknown'


class Transaction(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='transactions',
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    transaction_type = models.CharField(
        max_length=10,
        choices=TransactionType.choices,
    )
    merchant = models.CharField(max_length=255, blank=True, default='')
    description = models.TextField(blank=True, default='')
    category = models.ForeignKey(
        'categories.Category',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transactions',
    )
    source = models.CharField(
        max_length=20,
        choices=TransactionSource.choices,
        default=TransactionSource.MANUAL,
    )
    balance = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    raw_sms = models.TextField(blank=True, default='')
    occurred_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'transactions'
        ordering = ['-occurred_at']
        indexes = [
            models.Index(fields=['user', 'category', 'occurred_at']),
        ]

    def __str__(self):
        return f'{self.transaction_type} {self.amount} @ {self.merchant or "?"}'
