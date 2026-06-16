from django.contrib import admin

from categories.models import Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_global', 'user', 'is_active', 'created_at']
    list_filter = ['is_global', 'is_active']
    search_fields = ['name']
