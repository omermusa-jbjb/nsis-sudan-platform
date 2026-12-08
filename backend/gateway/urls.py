from django.urls import path
from gateway.views import SMSWebhookView, USSDWebhookView

urlpatterns = [
    path("gateway/ussd", USSDWebhookView.as_view(), name="gateway-ussd"),
    path("gateway/sms", SMSWebhookView.as_view(), name="gateway-sms"),
]
