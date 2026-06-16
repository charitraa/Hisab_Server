"""URL routes for SMS templates."""

from django.urls import path

from sms_templates.views import SmsTemplateDetailView, SmsTemplateListCreateView

app_name = 'sms_templates'

urlpatterns = [
    path('', SmsTemplateListCreateView.as_view(), name='list-create'),
    path('<int:template_id>/', SmsTemplateDetailView.as_view(), name='detail'),
]
