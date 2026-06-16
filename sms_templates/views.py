"""SMS template views.

Listing is public (the Flutter app fetches templates without auth); all writes
require an admin (``is_staff``) user.
"""

from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.views import APIView

from core.responses import success_response
from sms_templates.repositories import SmsTemplateRepository
from sms_templates.serializers import SmsTemplateSerializer, SmsTemplateWriteSerializer
from sms_templates.services import SmsTemplateService

TEMPLATES_VERSION_HEADER = 'X-Templates-Version'


class SmsTemplateListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdminUser()]
        return [AllowAny()]

    def get(self, request):
        since_version = request.query_params.get('since_version')
        if since_version is not None:
            try:
                since_version = int(since_version)
            except ValueError:
                raise ValidationError({'since_version': 'Must be an integer.'})

        templates = SmsTemplateService.list_active(since_version=since_version)
        latest_version = SmsTemplateService.latest_version()
        return success_response(
            data=SmsTemplateSerializer(templates, many=True).data,
            headers={TEMPLATES_VERSION_HEADER: str(latest_version)},
        )

    def post(self, request):
        serializer = SmsTemplateWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        template = SmsTemplateService.create(**serializer.validated_data)
        return success_response(
            data=SmsTemplateSerializer(template).data,
            message='Template created.',
            status=status.HTTP_201_CREATED,
        )


class SmsTemplateDetailView(APIView):
    permission_classes = [IsAdminUser]

    def _get_or_404(self, template_id):
        template = SmsTemplateRepository.get(template_id)
        if template is None:
            raise NotFound('Template not found.')
        return template

    def put(self, request, template_id):
        template = self._get_or_404(template_id)
        serializer = SmsTemplateWriteSerializer(template, data=request.data)
        serializer.is_valid(raise_exception=True)
        template = SmsTemplateService.update(template, **serializer.validated_data)
        return success_response(
            data=SmsTemplateSerializer(template).data,
            message='Template updated.',
        )

    def delete(self, request, template_id):
        template = self._get_or_404(template_id)
        SmsTemplateService.soft_delete(template)
        return success_response(message='Template deactivated.')
