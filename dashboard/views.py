"""Dashboard analytics views."""

from rest_framework.views import APIView

from core.responses import success_response
from dashboard import services


class DashboardSummaryView(APIView):

    def get(self, request):
        month = request.query_params.get('month', '')
        data = services.get_summary(request.user, month)
        return success_response(data=data)


class DailyTrendView(APIView):

    def get(self, request):
        month = request.query_params.get('month', '')
        data = services.get_daily_trend(request.user, month)
        return success_response(data=data)


class CategoryBreakdownView(APIView):

    def get(self, request):
        month = request.query_params.get('month', '')
        data = services.get_category_breakdown(request.user, month)
        return success_response(data=data)


class TopMerchantsView(APIView):

    def get(self, request):
        month = request.query_params.get('month', '')
        data = services.get_top_merchants(request.user, month)
        return success_response(data=data)


class SourceBreakdownView(APIView):

    def get(self, request):
        month = request.query_params.get('month', '')
        data = services.get_source_breakdown(request.user, month)
        return success_response(data=data)
