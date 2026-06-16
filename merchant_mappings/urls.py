"""URL routes for merchant mappings."""

from django.urls import path

from merchant_mappings.views import (
    MerchantMappingDetailView,
    MerchantMappingListCreateView,
)

app_name = 'merchant_mappings'

urlpatterns = [
    path('', MerchantMappingListCreateView.as_view(), name='list-create'),
    path('<int:mapping_id>/', MerchantMappingDetailView.as_view(), name='detail'),
]
