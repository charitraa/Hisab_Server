"""Business logic for SMS templates."""

from sms_templates.repositories import SmsTemplateRepository


class SmsTemplateService:
    repository = SmsTemplateRepository

    @classmethod
    def list_active(cls, since_version=None):
        return cls.repository.active(since_version=since_version)

    @classmethod
    def latest_version(cls):
        return cls.repository.latest_version()

    @classmethod
    def create(cls, **fields):
        return cls.repository.create(**fields)

    @classmethod
    def update(cls, template, **fields):
        return cls.repository.update(template, **fields)

    @classmethod
    def soft_delete(cls, template):
        return cls.repository.soft_delete(template)
