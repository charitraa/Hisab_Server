from django.contrib import admin

from budgets.models import Budget, BudgetAlert


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ['user', 'category', 'amount_limit', 'period', 'alert_at_percentage', 'is_active']
    list_filter = ['period', 'is_active']
    raw_id_fields = ['user', 'category']


@admin.register(BudgetAlert)
class BudgetAlertAdmin(admin.ModelAdmin):
    list_display = ['budget', 'current_spent', 'percentage_used', 'is_read', 'triggered_at']
    list_filter = ['is_read']
    raw_id_fields = ['budget']
