"""Serializers for categories."""

from rest_framework import serializers

from categories.models import Category


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'icon', 'is_global', 'is_active', 'created_at']
        read_only_fields = ['id', 'is_global', 'is_active', 'created_at']
