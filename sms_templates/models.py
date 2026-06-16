"""SMS parsing templates served to the Flutter client.

``version`` is a *global* monotonically increasing revision stamp: every
create/update assigns the next number across the whole table. This lets the
client cache the templates and re-fetch only when the max version changes
(see the ``X-Templates-Version`` response header and the ``since_version``
query parameter).
"""

from django.db import models


class SmsTransactionType(models.TextChoices):
    DEBIT = 'debit', 'Debit'
    CREDIT = 'credit', 'Credit'


class SmsTemplate(models.Model):
    sender_id = models.CharField(max_length=50, help_text='e.g. eSewa, NICASIA, KHALTI, FONEPAY')
    transaction_type = models.CharField(max_length=10, choices=SmsTransactionType.choices)
    regex_pattern = models.TextField()
    group_mapping = models.JSONField(
        default=dict,
        help_text='Maps field name to regex group index, e.g. {"amount": 1, "merchant": 2}',
    )
    sample_sms = models.TextField(blank=True, default='')
    is_active = models.BooleanField(default=True)
    version = models.PositiveIntegerField(default=0, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'sms_templates'
        ordering = ['sender_id', 'transaction_type']

    def __str__(self):
        return f'{self.sender_id} {self.transaction_type} (v{self.version})'
