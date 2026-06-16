"""Serializers for merchant-category mappings."""

from rest_framework import serializers

from categories.models import Category
from merchant_mappings.models import MerchantCategoryMap


class MerchantMappingSerializer(serializers.ModelSerializer):
    # The client reads the FK as `category_id`.
    category_id = serializers.IntegerField(read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = MerchantCategoryMap
        fields = [
            'id', 'merchant_pattern', 'category_id', 'category_name',
            'is_global', 'match_type', 'priority', 'created_at',
        ]
        read_only_fields = ['id', 'category_id', 'category_name', 'is_global', 'created_at']


class MerchantMappingWriteSerializer(serializers.Serializer):
    merchant_pattern = serializers.CharField(max_length=255)
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())
    match_type = serializers.ChoiceField(
        choices=MerchantCategoryMap._meta.get_field('match_type').choices,
        default='contains',
    )
    priority = serializers.IntegerField(default=0)
