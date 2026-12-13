from django.urls import path
from training.views import (
    IssueCertificateView,
    MeDigitalCVView,
    TrainingProgramDetailView,
    TrainingProgramListCreateView,
    VerifyCertificatePublicView,
)

urlpatterns = [
    path("programs", TrainingProgramListCreateView.as_view(), name="programs-list-create"),
    path("programs/", TrainingProgramListCreateView.as_view(), name="programs-list-create-slash"),
    path("programs/<uuid:pk>", TrainingProgramDetailView.as_view(), name="programs-detail"),
    path("programs/<uuid:pk>/", TrainingProgramDetailView.as_view(), name="programs-detail-slash"),
    path("training/courses", TrainingProgramListCreateView.as_view(), name="training-courses-list"),
    path("training/courses/", TrainingProgramListCreateView.as_view(), name="training-courses-list-slash"),
    path("training/courses/<uuid:pk>", TrainingProgramDetailView.as_view(), name="training-courses-detail"),
    path("training/courses/<uuid:pk>/", TrainingProgramDetailView.as_view(), name="training-courses-detail-slash"),
    path("certificates", IssueCertificateView.as_view(), name="certificates-issue"),
    path(
        "certificates/verify/<str:code>",
        VerifyCertificatePublicView.as_view(),
        name="certificates-verify",
    ),
    path("me/cv", MeDigitalCVView.as_view(), name="me-digital-cv"),
]
