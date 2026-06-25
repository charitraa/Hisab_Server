"""Seed the initial set of transaction-parsing templates.

Capture is now driven by **app notifications**, not SMS, so ``sender_id`` is
matched as a case-insensitive substring of ``"<package_name> <notification_title>"``
(e.g. ``"esewa"`` matches ``com.f1soft.esewa eSewa``). The regex then runs
against ``"<title>\\n<content>"``.

Patterns backed by a real notification sample are marked accordingly; the rest
are illustrative starting points — refine them via the admin or API once you
have a sample notification from that app. Re-running this command updates
existing rows (matched on sender_id + transaction_type) and bumps their version.
"""

from django.core.management.base import BaseCommand

from sms_templates.models import SmsTemplate, SmsTransactionType
from sms_templates.repositories import SmsTemplateRepository

TEMPLATES = [
    # ── eSewa (app notifications — confirmed from samples) ────────────────
    {
        'sender_id': 'esewa',
        'transaction_type': SmsTransactionType.CREDIT,
        'regex_pattern': r'received NPR\.?\s*([\d,]+(?:\.\d+)?) from ([\s\S]+?) in your eSewa',
        'group_mapping': {'amount': 1, 'merchant': 2},
        'sample_sms': 'You have received NPR. 450.0 from LAXMI SUNRISE BANK LTD. in your eSewa account. Thank you. eSewa.',
    },
    {
        'sender_id': 'esewa',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'transaction of Rs\.?\s*([\d,]+(?:\.\d+)?) for ([\s\S]+?) has been successfully',
        'group_mapping': {'amount': 1, 'merchant': 2},
        'sample_sms': 'Dear Charitra, Your transaction of Rs. 1000.0 for Bank Withdraw has been successfully completed. Thank you. eSewa.',
    },
    # ── Garima Digital Batuwa (eSewa-linked wallet — confirmed) ───────────
    {
        'sender_id': 'garima',
        'transaction_type': SmsTransactionType.CREDIT,
        'regex_pattern': r'credited by NPR\s*([\d,]+(?:\.\d+)?)[\s\S]*?Remarks:\s*([\s\S]+?)\s*Av Bal',
        'group_mapping': {'amount': 1, 'merchant': 2},
        'sample_sms': 'Dear RITA, your 1######01 has been credited by NPR 1,000.00 on 15/06/2026 21:50:09, Remarks: ESEWATXN Av Bal:1525.00.',
    },
    # ── Khalti (app notifications — illustrative, refine with samples) ────
    {
        'sender_id': 'khalti',
        'transaction_type': SmsTransactionType.CREDIT,
        'regex_pattern': r'(?:received|credited)\s+(?:NPR|Rs)\.?\s*([\d,]+(?:\.\d+)?)\s+from\s+([\s\S]+?)(?:\.|$)',
        'group_mapping': {'amount': 1, 'merchant': 2},
        'sample_sms': 'You received NPR 500.00 from Sita Gurung.',
    },
    {
        'sender_id': 'khalti',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'(?:paid|debited)\s+(?:NPR|Rs)\.?\s*([\d,]+(?:\.\d+)?)\s+(?:to|for)\s+([\s\S]+?)(?:\.|$)',
        'group_mapping': {'amount': 1, 'merchant': 2},
        'sample_sms': 'NPR 250.00 paid to Pathao.',
    },
    # ── FonePay (bank app / FonePay app — illustrative) ───────────────────
    {
        'sender_id': 'fonepay',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'(?:NPR|Rs)\.?\s*([\d,]+(?:\.\d+)?)\s+(?:paid|debited)[\s\S]*?(?:to|at)\s+([\s\S]+?)(?:\.|$)',
        'group_mapping': {'amount': 1, 'merchant': 2},
        'sample_sms': 'NPR 320.00 paid at Bhatbhateni via fonepay.',
    },
    # ── Banks (mobile-banking app notifications mirror the SMS text) ──────
    {
        'sender_id': 'prabhu',
        'transaction_type': SmsTransactionType.CREDIT,
        'regex_pattern': r'NPR\s+([\d,]+(?:\.\d+)?) has been deposited[\s\S]*?Rmk:\s*([\s\S]+?)\s*Thank You',
        'group_mapping': {'amount': 1, 'merchant': 2},
        'sample_sms': 'Dear CHARITRA, NPR 3,048.00 has been deposited in your A/C 324###18 on 14/06/2026 20:56:46. Rmk: TECHM/IME LTD Thank You ! Prabhu Bank',
    },
    {
        'sender_id': 'prabhu',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'NPR\s+([\d,]+(?:\.\d+)?) has been withdrawn[\s\S]*?Rmk:\s*([\s\S]+?)\s*Thank You',
        'group_mapping': {'amount': 1, 'merchant': 2},
        'sample_sms': 'Dear CHARITRA, NPR 12,010.00 has been withdrawn from your A/C 324###18 on 21/05/2026 17:11:23. Rmk: 172696729,fonepay,9847206 Thank You ! Prabhu Bank',
    },
    {
        'sender_id': 'laxmi',
        'transaction_type': SmsTransactionType.CREDIT,
        'regex_pattern': r'credited by NPR\s+([\d,]+(?:\.\d+)?)[\s\S]*?Remarks:\s*([\s\S]+?)\s*-Laxmi',
        'group_mapping': {'amount': 1, 'merchant': 2},
        'sample_sms': 'Dear Customer, Your #08205001 has been credited by NPR 11,468.86 on 23/04/26. Remarks:CMTPL01 -Laxmi Sunrise',
    },
    {
        'sender_id': 'laxmi',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'debited by NPR\s+([\d,]+(?:\.\d+)?)[\s\S]*?Remarks:\s*([\s\S]+?)\s*-Laxmi',
        'group_mapping': {'amount': 1, 'merchant': 2},
        'sample_sms': 'Dear Customer, Your #08205001 has been debited by NPR 10,000.00 on 23/04/26. Remarks:ESEWA LOAD/9847206256 -Laxmi Sunrise',
    },
    # ── Other banks (illustrative — need a real notification sample) ──────
    {
        'sender_id': 'nic',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'(?:Your a/c|A/C)[\s\S]*?debited[\s\S]*?(?:NPR|Rs)\.?\s*([\d,]+(?:\.\d+)?)[\s\S]*?(?:at|to)\s+([\s\S]+?)(?:\.|$)',
        'group_mapping': {'amount': 1, 'merchant': 2},
        'sample_sms': 'Your a/c is debited by NPR 1,200.00 at Daraz. Avbl Bal NPR 23,800.00. -NIC ASIA Bank',
    },
    {
        'sender_id': 'nmb',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'(?:Your a/c|A/C)[\s\S]*?debited[\s\S]*?(?:NPR|Rs)\.?\s*([\d,]+(?:\.\d+)?)[\s\S]*?(?:at|to)\s+([\s\S]+?)(?:\.|$)',
        'group_mapping': {'amount': 1, 'merchant': 2},
        'sample_sms': 'Your a/c debited by NPR 850.00 at NTC. Avbl Bal NPR 12,150.00. -NMB Bank',
    },
    {
        'sender_id': 'global',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'(?:Your a/c|A/C)[\s\S]*?debited[\s\S]*?(?:NPR|Rs)\.?\s*([\d,]+(?:\.\d+)?)[\s\S]*?(?:at|to)\s+([\s\S]+?)(?:\.|$)',
        'group_mapping': {'amount': 1, 'merchant': 2},
        'sample_sms': 'Your a/c debited by NPR 2,000.00 at Sastodeal. Avbl Bal NPR 45,000.00. -Global IME Bank',
    },
    {
        'sender_id': 'nabil',
        'transaction_type': SmsTransactionType.DEBIT,
        'regex_pattern': r'(?:Your a/c|A/C)[\s\S]*?debited[\s\S]*?(?:NPR|Rs)\.?\s*([\d,]+(?:\.\d+)?)[\s\S]*?(?:at|to)\s+([\s\S]+?)(?:\.|$)',
        'group_mapping': {'amount': 1, 'merchant': 2},
        'sample_sms': 'Your a/c debited by NPR 670.00 at Ncell. Avbl Bal NPR 8,330.00. -Nabil Bank',
    },
]


class Command(BaseCommand):
    help = 'Seed initial transaction-notification parsing templates for Nepali payment providers and banks.'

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

        # Remove templates that are no longer in the seed set — e.g. the old
        # SMS-keyed rows (eSewa, PRBU, …) superseded by notification-keyed ones.
        keep = {(s['sender_id'], s['transaction_type']) for s in TEMPLATES}
        stale = [
            t for t in SmsTemplate.objects.all()
            if (t.sender_id, t.transaction_type) not in keep
        ]
        for t in stale:
            t.delete()

        self.stdout.write(self.style.SUCCESS(
            f'Templates seeded ({created} created, {updated} updated, '
            f'{len(stale)} stale removed). '
            f'Latest version: {SmsTemplateRepository.latest_version()}.'
        ))
