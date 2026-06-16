"""Budget and budget-alert views (explicit APIViews)."""

from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.views import APIView

from budgets.repositories import BudgetAlertRepository, BudgetRepository
from budgets.serializers import (
    BudgetAlertSerializer,
    BudgetSerializer,
    BudgetWithUsageSerializer,
)
from budgets.services import BudgetService
from core.responses import success_response


class BudgetListCreateView(APIView):

    def get(self, request):
        budgets_with_usage = BudgetService.list_active(request.user)
        data = BudgetWithUsageSerializer(budgets_with_usage, many=True).data
        return success_response(data=data)

    def post(self, request):
        serializer = BudgetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        budget = BudgetService.create(user=request.user, **serializer.validated_data)
        return success_response(
            data=BudgetSerializer(budget).data,
            message='Budget created.',
            status=status.HTTP_201_CREATED,
        )


class BudgetDetailView(APIView):

    def _get_or_404(self, budget_id, user):
        budget = BudgetRepository.get_owned(budget_id, user)
        if budget is None:
            raise NotFound('Budget not found.')
        return budget

    def put(self, request, budget_id):
        budget = self._get_or_404(budget_id, request.user)
        serializer = BudgetSerializer(budget, data=request.data)
        serializer.is_valid(raise_exception=True)
        budget = BudgetService.update(budget, **serializer.validated_data)
        return success_response(
            data=BudgetSerializer(budget).data,
            message='Budget updated.',
        )

    def delete(self, request, budget_id):
        budget = self._get_or_404(budget_id, request.user)
        BudgetService.soft_delete(budget)
        return success_response(message='Budget deleted.')


class BudgetAlertListView(APIView):

    def get(self, request):
        alerts = BudgetAlertRepository.unread_for_user(request.user).select_related(
            'budget', 'budget__category',
        )
        return success_response(data=BudgetAlertSerializer(alerts, many=True).data)


class BudgetAlertMarkReadView(APIView):

    def post(self, request, alert_id):
        alert = BudgetAlertRepository.get_owned(alert_id, request.user)
        if alert is None:
            raise NotFound('Alert not found.')
        BudgetAlertRepository.mark_read(alert)
        return success_response(
            data=BudgetAlertSerializer(alert).data,
            message='Alert marked as read.',
        )
