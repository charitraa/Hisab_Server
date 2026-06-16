from django.contrib import admin

from sms_templates.models import SmsTemplate


@admin.register(SmsTemplate)
class SmsTemplateAdmin(admin.ModelAdmin):
    list_display = ['sender_id', 'transaction_type', 'version', 'is_active', 'updated_at']
    list_filter = ['sender_id', 'transaction_type', 'is_active']
    search_fields = ['sender_id', 'regex_pattern', 'sample_sms']
    readonly_fields = ['version', 'created_at', 'updated_at']
