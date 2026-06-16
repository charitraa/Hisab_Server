"""Seed the initial set of SMS parsing templates.

The regex patterns below are illustrative starting points covering the common
Nepali payment providers and banks. They are safe to refine later via the admin
or the API; re-running this command updates the existing rows (matched on
sender_id + transaction_type) and bumps their version.
"""

from django.core.management.base import BaseCommand

from sms_templates.models import SmsTemplate, SmsTransactionType
from sms_templates.repositories import SmsTemplateRepository

TEMPLATES = [
    {
        'sender_id': 'eSewa',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'Rs\.?\s*([\d,]+\.\d{2})\s+(?:has been )?(?:paid|debited).*?to\s+(.+?)\.?\s+.*?[Bb]alance.*?Rs\.?\s*([\d,]+\.\d{2})',
        'group_mapping': {'amount': 1, 'merchant': 2, 'balance': 3},
        'sample_sms': 'Rs. 500.00 has been paid to Foodmandu. Your eSewa balance is Rs. 1,500.00.',
    },
    {
        'sender_id': 'eSewa',
        'transaction_type': SmsTransactionType.CREDIT,
        'regex_pattern': r'Rs\.?\s*([\d,]+\.\d{2})\s+(?:has been )?(?:received|credited).*?from\s+(.+?)\.?\s+.*?[Bb]alance.*?Rs\.?\s*([\d,]+\.\d{2})',
        'group_mapping': {'amount': 1, 'merchant': 2, 'balance': 3},
        'sample_sms': 'Rs. 1,000.00 has been received from Ram Sharma. Your eSewa balance is Rs. 2,500.00.',
    },
    {
        'sender_id': 'KHALTI',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'NPR\s*([\d,]+\.\d{2})\s+(?:paid|debited).*?to\s+(.+?)\.?\s+.*?[Bb]alance.*?NPR\s*([\d,]+\.\d{2})',
        'group_mapping': {'amount': 1, 'merchant': 2, 'balance': 3},
        'sample_sms': 'NPR 250.00 paid to Pathao. Khalti balance: NPR 750.00.',
    },
    {
        'sender_id': 'KHALTI',
        'transaction_type': SmsTransactionType.CREDIT,
        'regex_pattern': r'NPR\s*([\d,]+\.\d{2})\s+(?:received|credited).*?from\s+(.+?)\.?\s+.*?[Bb]alance.*?NPR\s*([\d,]+\.\d{2})',
        'group_mapping': {'amount': 1, 'merchant': 2, 'balance': 3},
        'sample_sms': 'NPR 500.00 received from Sita Gurung. Khalti balance: NPR 1,250.00.',
    },
    {
        'sender_id': 'FONEPAY',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'(?:NPR|Rs\.?)\s*([\d,]+\.\d{2})\s+(?:paid|debited).*?(?:to|at)\s+(.+?)\.?\s+.*?[Bb]al.*?(?:NPR|Rs\.?)\s*([\d,]+\.\d{2})',
        'group_mapping': {'amount': 1, 'merchant': 2, 'balance': 3},
        'sample_sms': 'NPR 320.00 paid at Bhatbhateni via fonepay. Bal NPR 4,680.00.',
    },
    {
        'sender_id': 'NICASIA',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'(?:Your a/c|A/C).*?debited.*?(?:NPR|Rs\.?)\s*([\d,]+\.\d{2}).*?(?:at|to)\s+(.+?)\.?\s+.*?[Bb]al.*?(?:NPR|Rs\.?)\s*([\d,]+\.\d{2})',
        'group_mapping': {'amount': 1, 'merchant': 2, 'balance': 3},
        'sample_sms': 'Your a/c is debited by NPR 1,200.00 at Daraz. Avbl Bal NPR 23,800.00. -NIC ASIA Bank',
    },
    {
        'sender_id': 'NMB',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'(?:Your a/c|A/C).*?debited.*?(?:NPR|Rs\.?)\s*([\d,]+\.\d{2}).*?(?:at|to)\s+(.+?)\.?\s+.*?[Bb]al.*?(?:NPR|Rs\.?)\s*([\d,]+\.\d{2})',
        'group_mapping': {'amount': 1, 'merchant': 2, 'balance': 3},
        'sample_sms': 'Your a/c debited by NPR 850.00 at NTC. Avbl Bal NPR 12,150.00. -NMB Bank',
    },
    {
        'sender_id': 'GLOBALIME',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'(?:Your a/c|A/C).*?debited.*?(?:NPR|Rs\.?)\s*([\d,]+\.\d{2}).*?(?:at|to)\s+(.+?)\.?\s+.*?[Bb]al.*?(?:NPR|Rs\.?)\s*([\d,]+\.\d{2})',
        'group_mapping': {'amount': 1, 'merchant': 2, 'balance': 3},
        'sample_sms': 'Your a/c debited by NPR 2,000.00 at Sastodeal. Avbl Bal NPR 45,000.00. -Global IME Bank',
    },
    {
        'sender_id': 'NABIL',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'(?:Your a/c|A/C).*?debited.*?(?:NPR|Rs\.?)\s*([\d,]+\.\d{2}).*?(?:at|to)\s+(.+?)\.?\s+.*?[Bb]al.*?(?:NPR|Rs\.?)\s*([\d,]+\.\d{2})',
        'group_mapping': {'amount': 1, 'merchant': 2, 'balance': 3},
        'sample_sms': 'Your a/c debited by NPR 670.00 at Ncell. Avbl Bal NPR 8,330.00. -Nabil Bank',
    },
]


class Command(BaseCommand):
    help = 'Seed initial SMS parsing templates for Nepali payment providers and banks.'

    def handle(self, *args, **options):
        created, updated = 0, 0
        for spec in TEMPLATES:
            existing = SmsTemplate.objects.filter(
                sender_id=spec['sender_id'],
                transaction_type=spec['transaction_type'],
            ).first()
            fields = {k: v for k, v in spec.items() if k not in ('sender_id', 'transaction_type')}
            if existing is None:
                SmsTemplateRepository.create(**spec)
                created += 1
            else:
                SmsTemplateRepository.update(existing, **fields)
                updated += 1

        self.stdout.write(self.style.SUCCESS(
            f'SMS templates seeded ({created} created, {updated} updated). '
            f'Latest version: {SmsTemplateRepository.latest_version()}.'
        ))
