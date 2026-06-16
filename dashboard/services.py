"""Analytics queries for the dashboard."""

from decimal import Decimal

from django.db.models import Count, Sum
from django.db.models.functions import TruncDay

from transactions.models import Transaction, TransactionType


def _parse_month(month_str):
    """Return (year, month) ints from 'YYYY-MM', or None if invalid."""
    try:
        year, mon = month_str.split('-')
        return int(year), int(mon)
    except (ValueError, AttributeError):
        return None, None


def _base_qs(user, month_str):
    qs = Transaction.objects.filter(user=user)
    year, mon = _parse_month(month_str)
    if year:
        qs = qs.filter(occurred_at__year=year, occurred_at__month=mon)
    return qs


def _prev_month(year, month):
    if month == 1:
        return year - 1, 12
    return year, month - 1


def get_summary(user, month_str):
    qs = _base_qs(user, month_str)

    income = qs.filter(transaction_type=TransactionType.CREDIT).aggregate(
        total=Sum('amount'))['total'] or Decimal('0')
    expense = qs.filter(transaction_type=TransactionType.DEBIT).aggregate(
        total=Sum('amount'))['total'] or Decimal('0')
    count = qs.count()

    # Top category by spend
    top = (
        qs.filter(transaction_type=TransactionType.DEBIT, category__isnull=False)
        .values('category__name')
        .annotate(total=Sum('amount'))
        .order_by('-total')
        .first()
    )

    # Month-over-month change percentages
    year, mon = _parse_month(month_str)
    income_change = Decimal('0')
    expense_change = Decimal('0')
    if year:
        prev_year, prev_mon = _prev_month(year, mon)
        prev_qs = Transaction.objects.filter(
            user=user, occurred_at__year=prev_year, occurred_at__month=prev_mon)
        prev_income = prev_qs.filter(transaction_type=TransactionType.CREDIT).aggregate(
            total=Sum('amount'))['total'] or Decimal('0')
        prev_expense = prev_qs.filter(transaction_type=TransactionType.DEBIT).aggregate(
            total=Sum('amount'))['total'] or Decimal('0')
        if prev_income:
            income_change = ((income - prev_income) / prev_income * 100).quantize(Decimal('0.01'))
        if prev_expense:
            expense_change = ((expense - prev_expense) / prev_expense * 100).quantize(Decimal('0.01'))

    return {
        'total_income': float(income),
        'total_expense': float(expense),
        'net_balance': float(income - expense),
        'transaction_count': count,
        'top_category_name': top['category__name'] if top else None,
        'top_category_amount': float(top['total']) if top else 0,
        'income_change_pct': float(income_change),
        'expense_change_pct': float(expense_change),
    }


def get_daily_trend(user, month_str):
    qs = _base_qs(user, month_str)
    rows = (
        qs.annotate(day=TruncDay('occurred_at'))
        .values('day', 'transaction_type')
        .annotate(total=Sum('amount'))
        .order_by('day')
    )

    # Pivot by day
    by_day = {}
    for row in rows:
        day_str = row['day'].date().isoformat()
        if day_str not in by_day:
            by_day[day_str] = {'date': day_str, 'total_expense': 0.0, 'total_income': 0.0}
        if row['transaction_type'] == TransactionType.DEBIT:
            by_day[day_str]['total_expense'] = float(row['total'])
        else:
            by_day[day_str]['total_income'] = float(row['total'])

    return sorted(by_day.values(), key=lambda x: x['date'])


def get_category_breakdown(user, month_str):
    qs = _base_qs(user, month_str).filter(transaction_type=TransactionType.DEBIT)

    total_expense = qs.aggregate(total=Sum('amount'))['total'] or Decimal('0')

    rows = (
        qs.values(
            'category__id', 'category__name',
            'category__color_hex', 'category__icon',
        )
        .annotate(total=Sum('amount'), count=Count('id'))
        .order_by('-total')
    )

    result = []
    for row in rows:
        cat_total = row['total'] or Decimal('0')
        pct = float(cat_total / total_expense * 100) if total_expense else 0.0
        result.append({
            'category_id': row['category__id'] or 0,
            'category_name': row['category__name'] or 'Other',
            'color_hex': row['category__color_hex'] or '#8A9BB0',
            'icon_name': row['category__icon'] or 'category',
            'total': float(cat_total),
            'percentage': round(pct, 2),
            'transaction_count': row['count'],
        })
    return result


def get_top_merchants(user, month_str):
    qs = _base_qs(user, month_str).filter(
        transaction_type=TransactionType.DEBIT,
    ).exclude(merchant='')
    rows = (
        qs.values('merchant')
        .annotate(total=Sum('amount'), transaction_count=Count('id'))
        .order_by('-total')[:10]
    )
    return [
        {
            'merchant_name': row['merchant'],
            'total': float(row['total']),
            'transaction_count': row['transaction_count'],
        }
        for row in rows
    ]


def get_source_breakdown(user, month_str):
    qs = _base_qs(user, month_str)
    rows = (
        qs.values('source')
        .annotate(total=Sum('amount'), transaction_count=Count('id'))
        .order_by('-total')
    )
    return [
        {
            'source': row['source'],
            'total': float(row['total']),
            'transaction_count': row['transaction_count'],
        }
        for row in rows
    ]
