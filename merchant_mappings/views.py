"""Merchant-mapping views."""

from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.views import APIView

from core.responses import success_response
from merchant_mappings.repositories import MerchantMappingRepository
from merchant_mappings.serializers import (
    MerchantMappingSerializer,
    MerchantMappingWriteSerializer,
)
from merchant_mappings.services import MerchantMappingService


class MerchantMappingListCreateView(APIView):

    def get(self, request):
        mappings = MerchantMappingService.list_for_user(request.user)
        return success_response(data=MerchantMappingSerializer(mappings, many=True).data)

    def post(self, request):
        serializer = MerchantMappingWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        mapping = MerchantMappingService.create_override(
            user=request.user,
            **serializer.validated_data,
        )
        return success_response(
            data=MerchantMappingSerializer(mapping).data,
            message='Merchant mapping created.',
            status=status.HTTP_201_CREATED,
        )


class MerchantMappingDetailView(APIView):

    def _get_or_404(self, mapping_id, user):
        mapping = MerchantMappingRepository.get_owned(mapping_id, user)
        if mapping is None:
            # Either it doesn't exist or it's a global mapping the user can't touch.
            raise NotFound('Merchant mapping not found.')
        return mapping

    def put(self, request, mapping_id):
        mapping = self._get_or_404(mapping_id, request.user)
        serializer = MerchantMappingWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        mapping = MerchantMappingService.update_override(mapping, **serializer.validated_data)
        return success_response(
            data=MerchantMappingSerializer(mapping).data,
            message='Merchant mapping updated.',
        )

    def delete(self, request, mapping_id):
        mapping = self._get_or_404(mapping_id, request.user)
        MerchantMappingService.delete_override(mapping)
        return success_response(message='Merchant mapping deleted.')
