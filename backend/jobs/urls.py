from django.urls import path
from jobs.views import (
    CandidateContactDecisionView,
    EmployerContactRequestView,
    MeContactRequestListView,
    VacancyDetailView,
    VacancyListCreateView,
    VacancyMaskedCandidatesView,
)

urlpatterns = [
    path("vacancies", VacancyListCreateView.as_view(), name="vacancies-list-create"),
    path("vacancies/", VacancyListCreateView.as_view(), name="vacancies-list-create-slash"),
    path("vacancies/<uuid:pk>", VacancyDetailView.as_view(), name="vacancy-detail"),
    path("vacancies/<uuid:pk>/", VacancyDetailView.as_view(), name="vacancy-detail-slash"),
    path("jobs", VacancyListCreateView.as_view(), name="jobs-list-create"),
    path("jobs/", VacancyListCreateView.as_view(), name="jobs-list-create-slash"),
    path("jobs/<uuid:pk>", VacancyDetailView.as_view(), name="job-detail"),
    path("jobs/<uuid:pk>/", VacancyDetailView.as_view(), name="job-detail-slash"),
    path(
        "vacancies/<uuid:pk>/candidates",
        VacancyMaskedCandidatesView.as_view(),
        name="vacancy-masked-candidates",
    ),
    path(
        "vacancies/<uuid:pk>/contact-requests",
        EmployerContactRequestView.as_view(),
        name="vacancy-contact-requests",
    ),
    path(
        "me/contact-requests",
        MeContactRequestListView.as_view(),
        name="me-contact-requests-list",
    ),
    path(
        "me/contact-requests/<uuid:pk>",
        CandidateContactDecisionView.as_view(),
        name="me-contact-request-decision",
    ),
]
