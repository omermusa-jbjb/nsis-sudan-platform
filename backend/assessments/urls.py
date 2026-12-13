from django.urls import path
from assessments.views import (
    AdminAssessmentBankView,
    AdminSkillCatalogView,
    AssessmentListView,
    DirectFieldEvaluationView,
    MeSkillsView,
    SkillCatalogView,
    StartAssessmentAttemptView,
    SubmitAssessmentAttemptView,
)

urlpatterns = [
    path("skills", SkillCatalogView.as_view(), name="skills-catalog"),
    path("skills/", SkillCatalogView.as_view(), name="skills-catalog-slash"),
    path("me/skills", MeSkillsView.as_view(), name="me-skills"),
    path("me/skills/", MeSkillsView.as_view(), name="me-skills-slash"),
    path("me/skills/<uuid:pk>", MeSkillsView.as_view(), name="me-skills-detail"),
    path("me/skills/<uuid:pk>/", MeSkillsView.as_view(), name="me-skills-detail-slash"),
    path("assessments", AssessmentListView.as_view(), name="assessments-list"),
    path("assessments/", AssessmentListView.as_view(), name="assessments-list-slash"),
    path("assessments/<uuid:pk>/attempts", StartAssessmentAttemptView.as_view(), name="assessment-start"),
    path("assessments/<uuid:pk>/attempts/", StartAssessmentAttemptView.as_view(), name="assessment-start-slash"),
    path("attempts/<uuid:pk>/submit", SubmitAssessmentAttemptView.as_view(), name="attempt-submit"),
    path("attempts/<uuid:pk>/submit/", SubmitAssessmentAttemptView.as_view(), name="attempt-submit-slash"),
    path("trainer/direct-evaluate", DirectFieldEvaluationView.as_view(), name="trainer-direct-evaluate"),
    path("admin/skills", AdminSkillCatalogView.as_view(), name="admin-skills"),
    path("admin/assessment-items", AdminAssessmentBankView.as_view(), name="admin-assessment-items"),
]
