"""URL routes for transactions."""

from django.urls import path

from transactions.views import TransactionListCreateView

app_name = 'transactions'

urlpatterns = [
    path('', TransactionListCreateView.as_view(), name='list-create'),
]
