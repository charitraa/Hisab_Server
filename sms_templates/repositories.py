"""Data-access layer for SMS templates."""

from django.db.models import Max

from sms_templates.models import SmsTemplate


class SmsTemplateRepository:

    @staticmethod
    def next_version():
        """The next global revision number across all templates."""
        current = SmsTemplate.objects.aggregate(m=Max('version'))['m'] or 0
        return current + 1

    @staticmethod
    def latest_version():
        return SmsTemplate.objects.aggregate(m=Max('version'))['m'] or 0

    @staticmethod
    def active(since_version=None):
        qs = SmsTemplate.objects.filter(is_active=True)
        if since_version is not None:
            qs = qs.filter(version__gt=since_version)
        return qs

    @staticmethod
    def get(template_id):
        return SmsTemplate.objects.filter(id=template_id).first()

    @staticmethod
    def create(**fields):
        return SmsTemplate.objects.create(version=SmsTemplateRepository.next_version(), **fields)

    @staticmethod
    def update(template, **fields):
        for field, value in fields.items():
            setattr(template, field, value)
        # Auto-increment the global revision on every update.
        template.version = SmsTemplateRepository.next_version()
        template.save()
        return template

    @staticmethod
    def soft_delete(template):
        template.is_active = False
        template.version = SmsTemplateRepository.next_version()
        template.save(update_fields=['is_active', 'version', 'updated_at'])
        return template
