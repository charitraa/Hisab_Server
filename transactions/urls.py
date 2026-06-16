"""URL routes for transactions."""

from django.urls import path

from transactions.views import BulkSyncView, TransactionDetailView, TransactionListCreateView

app_name = 'transactions'

urlpatterns = [
    path('', TransactionListCreateView.as_view(), name='list-create'),
    path('<int:transaction_id>/', TransactionDetailView.as_view(), name='detail'),
    path('bulk-sync/', BulkSyncView.as_view(), name='bulk-sync'),
]
