"""URL configuration for hisab_backend project."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),

    path('api/auth/', include('users.urls')),
    path('api/categories/', include('categories.urls')),
    path('api/transactions/', include('transactions.urls')),
    path('api/', include('budgets.urls')),  # /api/budgets/ and /api/budget-alerts/
    path('api/sms-templates/', include('sms_templates.urls')),
    path('api/merchant-mappings/', include('merchant_mappings.urls')),
    path('api/dashboard/', include('dashboard.urls')),
]
