from django.urls import path
from training.views import (
    IssueCertificateView,
    MeDigitalCVView,
    TrainingProgramListCreateView,
    VerifyCertificatePublicView,
)

urlpatterns = [
    path("programs", TrainingProgramListCreateView.as_view(), name="programs-list-create"),
    path("certificates", IssueCertificateView.as_view(), name="certificates-issue"),
    path(
        "certificates/verify/<str:code>",
        VerifyCertificatePublicView.as_view(),
        name="certificates-verify",
    ),
    path("me/cv", MeDigitalCVView.as_view(), name="me-digital-cv"),
]
