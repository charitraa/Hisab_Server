"""Transaction views."""

from rest_framework import status
from rest_framework.views import APIView

from core.responses import error_response, success_response
from transactions.serializers import (
    BulkSyncRequestSerializer,
    TransactionCreateSerializer,
    TransactionSerializer,
    TransactionUpdateSerializer,
)
from transactions.services import TransactionService


class TransactionListCreateView(APIView):

    def get(self, request):
        filters = {
            'month': request.query_params.get('month'),
            'category_id': request.query_params.get('category_id'),
            'source': request.query_params.get('source'),
            'type': request.query_params.get('type'),
        }
        transactions = TransactionService.list_for_user(request.user, filters=filters)
        return success_response(data=TransactionSerializer(transactions, many=True).data)

    def post(self, request):
        serializer = TransactionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        vd = serializer.validated_data
        transaction = TransactionService.create_transaction(
            user=request.user,
            amount=vd['amount'],
            transaction_type=vd['transaction_type'],
            merchant=vd.get('merchant_name', ''),
            description=vd.get('description', ''),
            category=vd.get('category'),
            source=vd.get('source', 'manual'),
            raw_sms=vd.get('raw_sms', ''),
            occurred_at=vd.get('occurred_at'),
        )
        return success_response(
            data=TransactionSerializer(transaction).data,
            message='Transaction recorded.',
            status=status.HTTP_201_CREATED,
        )


class TransactionDetailView(APIView):

    def put(self, request, transaction_id):
        serializer = TransactionUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        vd = serializer.validated_data

        # Map frontend field aliases to model field names
        update_fields = {}
        if 'amount' in vd:
            update_fields['amount'] = vd['amount']
        if 'transaction_type' in vd:
            update_fields['transaction_type'] = vd['transaction_type']
        if 'merchant_name' in vd:
            update_fields['merchant'] = vd['merchant_name']
        if 'description' in vd:
            update_fields['description'] = vd['description']
        if 'category' in vd:
            update_fields['category'] = vd['category']
        if 'source' in vd:
            update_fields['source'] = vd['source']
        if 'occurred_at' in vd:
            update_fields['occurred_at'] = vd['occurred_at']
        if 'raw_sms' in vd:
            update_fields['raw_sms'] = vd['raw_sms']

        transaction = TransactionService.update_transaction(
            user=request.user,
            transaction_id=transaction_id,
            **update_fields,
        )
        if transaction is None:
            return error_response(message='Transaction not found.', status=status.HTTP_404_NOT_FOUND)
        return success_response(data=TransactionSerializer(transaction).data)

    def delete(self, request, transaction_id):
        deleted = TransactionService.delete_transaction(request.user, transaction_id)
        if not deleted:
            return error_response(message='Transaction not found.', status=status.HTTP_404_NOT_FOUND)
        return success_response(message='Transaction deleted.', status=status.HTTP_204_NO_CONTENT)


class BulkSyncView(APIView):

    def post(self, request):
        serializer = BulkSyncRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        transactions_data = []
        for item in serializer.validated_data['transactions']:
            transactions_data.append({
                'amount': item['amount'],
                'transaction_type': item['transaction_type'],
                'merchant': item.get('merchant_name', ''),
                'description': item.get('description', ''),
                'category': item.get('category'),
                'source': item.get('source', 'manual'),
                'raw_sms': item.get('raw_sms', ''),
                'occurred_at': item.get('occurred_at'),
            })
        result = TransactionService.bulk_sync(request.user, transactions_data)
        return success_response(data=result, status=status.HTTP_200_OK)
