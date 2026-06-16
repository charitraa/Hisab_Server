"""Serializers for categories."""

from rest_framework import serializers

from categories.models import Category


class CategorySerializer(serializers.ModelSerializer):
    icon_name = serializers.CharField(source='icon', default='')
    is_system = serializers.BooleanField(source='is_global', read_only=True)
    user_id = serializers.IntegerField(source='user.id', read_only=True, default=None)

    class Meta:
        model = Category
        fields = ['id', 'name', 'icon_name', 'color_hex', 'is_system', 'user_id', 'created_at']
        read_only_fields = ['id', 'is_system', 'user_id', 'created_at']

    def create(self, validated_data):
        # icon_name is source-mapped to icon
        if 'icon' in validated_data:
            validated_data['icon'] = validated_data.pop('icon')
        return super().create(validated_data)
