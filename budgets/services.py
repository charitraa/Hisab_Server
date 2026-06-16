"""Business logic for budgets and the post-transaction alert check."""

from decimal import Decimal

from budgets.repositories import (
    BudgetAlertRepository,
    BudgetRepository,
    period_start,
)


class BudgetService:
    repository = BudgetRepository
    alert_repository = BudgetAlertRepository

    # ---- CRUD ----------------------------------------------------------

    @classmethod
    def list_active(cls, user):
        """Active budgets annotated with current spend and percentage used."""
        budgets = cls.repository.active_for_user(user).select_related('category')
        return [cls.with_usage(budget) for budget in budgets]

    @classmethod
    def create(cls, user, **fields):
        return cls.repository.create(user=user, **fields)

    @classmethod
    def update(cls, budget, **fields):
        for field, value in fields.items():
            setattr(budget, field, value)
        budget.save()
        return budget

    @classmethod
    def soft_delete(cls, budget):
        return cls.repository.soft_delete(budget)

    # ---- Usage computation --------------------------------------------

    @classmethod
    def compute_spent(cls, budget):
        """Total debit spending for this budget's scope in the current period."""
        # Imported here to avoid a circular import (transactions -> budgets).
        from transactions.repositories import TransactionRepository

        since = period_start(budget.period)
        return TransactionRepository.spent_total(
            user=budget.user,
            since=since,
            category=budget.category,  # None => overall spending
        )

    @classmethod
    def with_usage(cls, budget):
        """Return a dict of the budget plus computed spend/percentage."""
        spent = Decimal(str(cls.compute_spent(budget)))
        limit = budget.amount_limit
        percentage = (spent / limit * 100) if limit and limit > 0 else Decimal('0')
        return {
            'budget': budget,
            'current_spent': spent,
            'percentage_used': round(percentage, 2),
        }

    # ---- Post-transaction alert check ---------------------------------

    @classmethod
    def check_after_transaction(cls, transaction):
        """Create alerts for any budget crossed/exceeded by this transaction.

        Called synchronously by TransactionService after a transaction is
        saved. Only spending (debit) transactions can push a budget over.
        """
        from transactions.models import TransactionType

        if transaction.transaction_type != TransactionType.DEBIT:
            return []

        budgets = cls.repository.active_matching(
            user=transaction.user,
            category=transaction.category,
        )

        created_alerts = []
        for budget in budgets:
            alert = cls._evaluate_budget(budget)
            if alert is not None:
                created_alerts.append(alert)
        return created_alerts

    @classmethod
    def _evaluate_budget(cls, budget):
        """Create a BudgetAlert if the threshold is crossed and none exists yet this period."""
        usage = cls.with_usage(budget)
        percentage = usage['percentage_used']

        if percentage < budget.alert_at_percentage:
            return None

        # De-duplicate: only one alert per budget per period.
        since = period_start(budget.period)
        if cls.alert_repository.has_alert_since(budget, since):
            return None

        alert = cls.alert_repository.create(
            budget=budget,
            current_spent=usage['current_spent'],
            percentage_used=percentage,
        )
        cls.send_budget_alert_push(alert)
        return alert

    # ---- Notifications -------------------------------------------------

    @staticmethod
    def send_budget_alert_push(alert):
        """Placeholder FCM push hook — wired up later.

        Intentionally a no-op for now. When FCM is integrated this should look
        up the user's device tokens and send a push describing ``alert``.
        """
        # TODO(fcm): send push notification for `alert` via Firebase Cloud Messaging.
        return None
