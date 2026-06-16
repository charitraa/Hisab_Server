"""Seed the system-wide global categories."""

from django.core.management.base import BaseCommand

from categories.models import OTHER_CATEGORY_NAME, Category

GLOBAL_CATEGORIES = [
    (OTHER_CATEGORY_NAME, 'category'),
    ('Food', 'restaurant'),
    ('Transport', 'directions_car'),
    ('Shopping', 'shopping_bag'),
    ('Groceries', 'local_grocery_store'),
    ('Bills', 'receipt'),
    ('Entertainment', 'movie'),
    ('Health', 'local_hospital'),
]


class Command(BaseCommand):
    help = 'Seed global spending categories.'

    def handle(self, *args, **options):
        created = 0
        for name, icon in GLOBAL_CATEGORIES:
            _, was_created = Category.objects.get_or_create(
                name=name,
                is_global=True,
                defaults={'icon': icon},
            )
            created += int(was_created)
        self.stdout.write(self.style.SUCCESS(
            f'Seeded global categories ({created} new, {len(GLOBAL_CATEGORIES)} total).'
        ))
