"""Serializers for transactions."""

from rest_framework import serializers

from categories.models import Category
from transactions.models import Transaction, TransactionSource, TransactionType


class TransactionSerializer(serializers.ModelSerializer):
    merchant_name = serializers.CharField(source='merchant', default='')
    category_id = serializers.IntegerField(source='category.id', read_only=True, default=None)
    category_name = serializers.CharField(source='category.name', read_only=True, default=None)
    date = serializers.DateTimeField(source='occurred_at')
    sms_fingerprint = serializers.CharField(source='raw_sms', default='')

    class Meta:
        model = Transaction
        fields = [
            'id', 'amount', 'transaction_type', 'merchant_name', 'description',
            'category_id', 'category_name', 'source', 'date', 'sms_fingerprint', 'created_at',
        ]
        read_only_fields = ['id', 'category_name', 'created_at']


class TransactionCreateSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    transaction_type = serializers.ChoiceField(choices=TransactionType.choices)
    merchant_name = serializers.CharField(max_length=255, required=False, allow_blank=True, default='')
    description = serializers.CharField(required=False, allow_blank=True, default='')
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        required=False,
        allow_null=True,
        source='category',
    )
    source = serializers.ChoiceField(
        choices=TransactionSource.choices,
        required=False,
        default=TransactionSource.MANUAL,
    )
    date = serializers.DateTimeField(required=False, source='occurred_at')
    sms_fingerprint = serializers.CharField(required=False, allow_blank=True, allow_null=True, default='', source='raw_sms')


class TransactionUpdateSerializer(TransactionCreateSerializer):
    amount = serializers.DecimalField(max_digits=12, decimal_places=2, required=False)
    transaction_type = serializers.ChoiceField(choices=TransactionType.choices, required=False)


class BulkSyncItemSerializer(TransactionCreateSerializer):
    pass


class BulkSyncRequestSerializer(serializers.Serializer):
    transactions = BulkSyncItemSerializer(many=True)
