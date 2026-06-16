from django.contrib import admin

from transactions.models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['user', 'transaction_type', 'amount', 'merchant', 'category', 'occurred_at']
    list_filter = ['transaction_type', 'occurred_at']
    search_fields = ['merchant', 'raw_sms']
    raw_id_fields = ['user', 'category']
