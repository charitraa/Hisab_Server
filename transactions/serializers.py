"""Serializers for transactions."""

from rest_framework import serializers

from categories.models import Category
from transactions.models import Transaction, TransactionType


class TransactionSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True, default=None)

    class Meta:
        model = Transaction
        fields = [
            'id', 'amount', 'transaction_type', 'merchant',
            'category', 'category_name', 'balance', 'raw_sms',
            'occurred_at', 'created_at',
        ]
        read_only_fields = ['id', 'category_name', 'created_at']


class TransactionCreateSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    transaction_type = serializers.ChoiceField(choices=TransactionType.choices)
    merchant = serializers.CharField(max_length=255, required=False, allow_blank=True, default='')
    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        required=False,
        allow_null=True,
    )
    balance = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    raw_sms = serializers.CharField(required=False, allow_blank=True, default='')
    occurred_at = serializers.DateTimeField(required=False)
