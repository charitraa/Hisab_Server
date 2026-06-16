"""Transaction views."""

from rest_framework import status
from rest_framework.views import APIView

from core.responses import success_response
from transactions.serializers import TransactionCreateSerializer, TransactionSerializer
from transactions.services import TransactionService


class TransactionListCreateView(APIView):

    def get(self, request):
        transactions = TransactionService.list_for_user(request.user)
        return success_response(data=TransactionSerializer(transactions, many=True).data)

    def post(self, request):
        serializer = TransactionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        transaction = TransactionService.create_transaction(
            user=request.user,
            **serializer.validated_data,
        )
        return success_response(
            data=TransactionSerializer(transaction).data,
            message='Transaction recorded.',
            status=status.HTTP_201_CREATED,
        )
