from django.urls import path
from jobs.views import (
    CandidateContactDecisionView,
    EmployerContactRequestView,
    MeContactRequestListView,
    VacancyListCreateView,
    VacancyMaskedCandidatesView,
)

urlpatterns = [
    path("vacancies", VacancyListCreateView.as_view(), name="vacancies-list-create"),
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
