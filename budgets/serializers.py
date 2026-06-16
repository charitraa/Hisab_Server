"""Serializers for budgets and budget alerts."""

from rest_framework import serializers

from budgets.models import Budget, BudgetAlert


class BudgetSerializer(serializers.ModelSerializer):
    """Read/write serializer for a budget (no computed fields)."""

    category_name = serializers.CharField(source='category.name', read_only=True, default=None)

    class Meta:
        model = Budget
        fields = [
            'id', 'category', 'category_name', 'amount_limit',
            'period', 'alert_at_percentage', 'is_active', 'created_at',
        ]
        read_only_fields = ['id', 'category_name', 'is_active', 'created_at']


class BudgetWithUsageSerializer(serializers.Serializer):
    """Wraps a budget with its computed current spend and percentage used."""

    def to_representation(self, instance):
        budget = instance['budget']
        data = BudgetSerializer(budget).data
        data['current_spent'] = str(instance['current_spent'])
        data['percentage_used'] = float(instance['percentage_used'])
        return data


class BudgetAlertSerializer(serializers.ModelSerializer):
    budget_id = serializers.IntegerField(source='budget.id', read_only=True)
    category_name = serializers.CharField(
        source='budget.category.name', read_only=True, default=None,
    )
    amount_limit = serializers.DecimalField(
        source='budget.amount_limit', max_digits=10, decimal_places=2, read_only=True,
    )

    class Meta:
        model = BudgetAlert
        fields = [
            'id', 'budget_id', 'category_name', 'amount_limit',
            'current_spent', 'percentage_used', 'is_read', 'triggered_at',
        ]
        read_only_fields = fields
