"""Seed the global (system-wide) merchant -> category mappings.

Depends on the global categories existing — run ``seed_categories`` first.
"""

from django.core.management.base import BaseCommand

from categories.models import Category
from merchant_mappings.models import MatchType, MerchantCategoryMap

# merchant pattern -> category name
GLOBAL_MAPPINGS = [
    ('Foodmandu', 'Food'),
    ('Pathao', 'Transport'),
    ('InDrive', 'Transport'),
    ('Daraz', 'Shopping'),
    ('Bhatbhateni', 'Groceries'),
    ('Sastodeal', 'Shopping'),
    ('NTC', 'Bills'),
    ('Ncell', 'Bills'),
    ('Nepal Electricity', 'Bills'),
]


class Command(BaseCommand):
    help = 'Seed global merchant-to-category mappings.'

    def handle(self, *args, **options):
        created, skipped, missing = 0, 0, []
        for pattern, category_name in GLOBAL_MAPPINGS:
            category = Category.objects.filter(
                name=category_name, is_global=True,
            ).first()
            if category is None:
                missing.append(category_name)
                continue

            _, was_created = MerchantCategoryMap.objects.get_or_create(
                merchant_pattern=pattern,
                is_global=True,
                user=None,
                defaults={
                    'category': category,
                    'match_type': MatchType.CONTAINS,
                    'priority': 100,
                },
            )
            created += int(was_created)
            skipped += int(not was_created)

        self.stdout.write(self.style.SUCCESS(
            f'Merchant mappings seeded ({created} new, {skipped} already present).'
        ))
        if missing:
            self.stdout.write(self.style.WARNING(
                'Missing global categories (run seed_categories first): '
                + ', '.join(sorted(set(missing)))
            ))
