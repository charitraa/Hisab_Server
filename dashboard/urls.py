"""URL routes for dashboard analytics."""

from django.urls import path

from dashboard.views import (
    CategoryBreakdownView,
    DailyTrendView,
    DashboardSummaryView,
    SourceBreakdownView,
    TopMerchantsView,
)

app_name = 'dashboard'

urlpatterns = [
    path('summary/', DashboardSummaryView.as_view(), name='summary'),
    path('daily-trend/', DailyTrendView.as_view(), name='daily-trend'),
    path('by-category/', CategoryBreakdownView.as_view(), name='by-category'),
    path('top-merchants/', TopMerchantsView.as_view(), name='top-merchants'),
    path('source-breakdown/', SourceBreakdownView.as_view(), name='source-breakdown'),
]
