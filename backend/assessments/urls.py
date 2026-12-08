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
    path("me/skills", MeSkillsView.as_view(), name="me-skills"),
    path("assessments", AssessmentListView.as_view(), name="assessments-list"),
    path("assessments/<uuid:pk>/attempts", StartAssessmentAttemptView.as_view(), name="assessment-start"),
    path("attempts/<uuid:pk>/submit", SubmitAssessmentAttemptView.as_view(), name="attempt-submit"),
    path("trainer/direct-evaluate", DirectFieldEvaluationView.as_view(), name="trainer-direct-evaluate"),
    path("admin/skills", AdminSkillCatalogView.as_view(), name="admin-skills"),
    path("admin/assessment-items", AdminAssessmentBankView.as_view(), name="admin-assessment-items"),
]
