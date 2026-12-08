from django.urls import path
from analytics.views import (
    AdminAppealDecisionView,
    AdminAuditLogListView,
    AnalyticsExportView,
    AnalyticsGapsView,
    BaldnaExchangeSimulatorView,
    FairnessAuditListView,
    FairnessHumanReviewView,
    ModelMetricsAuditView,
)

urlpatterns = [
    path("analytics/gaps", AnalyticsGapsView.as_view(), name="analytics-gaps"),
    path("analytics/model-metrics", ModelMetricsAuditView.as_view(), name="analytics-model-metrics"),
    path("analytics/export", AnalyticsExportView.as_view(), name="analytics-export"),
    path("analytics/baldna/sync", BaldnaExchangeSimulatorView.as_view(), name="analytics-baldna-sync"),
    path("analytics/fairness", FairnessAuditListView.as_view(), name="analytics-fairness"),
    path(
        "analytics/fairness/<uuid:pk>/review",
        FairnessHumanReviewView.as_view(),
        name="analytics-fairness-review",
    ),
    path(
        "admin/appeals/<uuid:pk>/decide",
        AdminAppealDecisionView.as_view(),
        name="admin-appeal-decide",
    ),
    path("admin/audit-logs", AdminAuditLogListView.as_view(), name="admin-audit-logs"),
]
