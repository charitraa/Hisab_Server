"""Serializers for SMS templates."""

from rest_framework import serializers

from sms_templates.models import SmsTemplate


class SmsTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = SmsTemplate
        fields = [
            'id', 'sender_id', 'transaction_type', 'regex_pattern',
            'group_mapping', 'sample_sms', 'is_active', 'version',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'version', 'created_at', 'updated_at']


class SmsTemplateWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = SmsTemplate
        fields = [
            'sender_id', 'transaction_type', 'regex_pattern',
            'group_mapping', 'sample_sms', 'is_active',
        ]
