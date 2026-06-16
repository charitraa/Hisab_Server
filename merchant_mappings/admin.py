from django.contrib import admin

from merchant_mappings.models import MerchantCategoryMap


@admin.register(MerchantCategoryMap)
class MerchantCategoryMapAdmin(admin.ModelAdmin):
    list_display = ['merchant_pattern', 'category', 'match_type', 'is_global', 'user', 'priority']
    list_filter = ['is_global', 'match_type']
    search_fields = ['merchant_pattern']
    raw_id_fields = ['user', 'category']
