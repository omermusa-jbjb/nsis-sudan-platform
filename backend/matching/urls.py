from django.urls import path
from matching.views import (
    AppealRecommendationView,
    ExpressVacancyInterestView,
    MeJobRecommendationsView,
    MeSkillGapView,
    MeTrainingRecommendationsView,
)

urlpatterns = [
    path("me/gap", MeSkillGapView.as_view(), name="me-skill-gap"),
    path("me/gap/", MeSkillGapView.as_view(), name="me-skill-gap-slash"),
    path("matching/gap", MeSkillGapView.as_view(), name="matching-gap"),
    path("matching/gap/", MeSkillGapView.as_view(), name="matching-gap-slash"),
    path(
        "me/recommendations/training",
        MeTrainingRecommendationsView.as_view(),
        name="me-recommendations-training",
    ),
    path(
        "me/recommendations/training/",
        MeTrainingRecommendationsView.as_view(),
        name="me-recommendations-training-slash",
    ),
    path(
        "me/recommendations/jobs",
        MeJobRecommendationsView.as_view(),
        name="me-recommendations-jobs",
    ),
    path(
        "me/recommendations/jobs/",
        MeJobRecommendationsView.as_view(),
        name="me-recommendations-jobs-slash",
    ),
    path(
        "me/recommendations/<uuid:pk>/appeal",
        AppealRecommendationView.as_view(),
        name="me-recommendation-appeal",
    ),
    path(
        "me/vacancies/<uuid:pk>/interest",
        ExpressVacancyInterestView.as_view(),
        name="me-vacancy-interest",
    ),
]
