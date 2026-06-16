"""URL routes for budgets and budget alerts."""

from django.urls import path

from budgets.views import (
    BudgetAlertListView,
    BudgetAlertMarkReadView,
    BudgetDetailView,
    BudgetListCreateView,
)

app_name = 'budgets'

urlpatterns = [
    path('budgets/', BudgetListCreateView.as_view(), name='budget-list-create'),
    path('budgets/<int:budget_id>/', BudgetDetailView.as_view(), name='budget-detail'),
    path('budget-alerts/', BudgetAlertListView.as_view(), name='alert-list'),
    path('budget-alerts/<int:alert_id>/mark-read/', BudgetAlertMarkReadView.as_view(), name='alert-mark-read'),
    path('budget-alerts/<int:alert_id>/read/', BudgetAlertMarkReadView.as_view(), name='alert-read'),
]
