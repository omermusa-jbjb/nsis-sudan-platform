"""
Group 3 Physical Database Tables (cont. §5.8.4 - Table 5.11) + Materialized View Gov_Dashboard (§5.8.5):
18. FairnessAudit (Algorithmic fairness metrics DIR, EOD, DPD, Brier; N < 30 human_review)
21. Audit_Log (Append-only security audit log)
+ Gov_Dashboard Materialized View SQL definition & query helper
"""
from django.core.exceptions import PermissionDenied
from django.db import models
from django.db.models import Q
from core.crypto import uuid7


class FairnessAudit(models.Model):
    """
    Table 18: FairnessAudit (Aggregated fairness metrics per group;
    status IN ('pass','warning','fail','human_review') where N < 30 triggers human_review).
    """

    STATUS_CHOICES = [
        ("pass", "مطابق لمعايير العدالة"),
        ("warning", "تنبيه انحراف طفيف"),
        ("fail", "مخالف للعتبة (يتطلب تدخلاً)"),
        ("human_review", "مراجعة نوعية بشرية (N < 30)"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    audit_period = models.CharField(max_length=24, db_index=True)
    metric_name = models.CharField(max_length=32)  # DIR, EOD, DPD, Brier
    group_attribute = models.CharField(max_length=32)  # gender, region, is_displaced, education
    group_value = models.CharField(max_length=64)
    sample_size = models.PositiveIntegerField(default=0)
    metric_value = models.DecimalField(max_digits=6, decimal_places=4, default=1.0000)
    threshold = models.DecimalField(max_digits=6, decimal_places=4, default=0.8000)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pass")
    model_version = models.CharField(max_length=40, default="rule-calibrated-v1.0")
    reviewed_by = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_fairness_audits",
        db_column="reviewed_by",
    )
    review_note = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "FairnessAudit"
        constraints = [
            models.CheckConstraint(
                check=Q(status__in=["pass", "warning", "fail", "human_review"]),
                name="chk_fairness_audit_status",
            ),
        ]
        indexes = [
            models.Index(
                fields=["audit_period", "metric_name", "group_attribute"],
                name="idx_fairness_period_metric_grp",
            ),
        ]


class Audit_Log(models.Model):
    """
    Table 21: Audit_Log (Append-only immutable audit trail for sensitive operations - NFR-03).
    Blocks UPDATE and DELETE at the application model layer as well as DB privileges.
    """

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    actor = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
        db_column="actor_id",
    )
    action = models.CharField(max_length=80, db_index=True)
    target_type = models.CharField(max_length=80)
    target_id = models.CharField(max_length=64, blank=True, default="")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = "Audit_Log"
        indexes = [
            models.Index(
                fields=["actor", "created_at"], name="idx_audit_actor_created"
            ),
        ]

    def save(self, *args, **kwargs):
        if not self._state.adding and Audit_Log.objects.filter(pk=self.pk).exists():
            raise PermissionDenied("سجل التدقيق Audit_Log إلحاقي فقط (Append-only) ولا يُسمح بتعديله.")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise PermissionDenied("سجل التدقيق Audit_Log إلحاقي فقط (Append-only) ولا يُسمح بحذفه.")


# SQL Definition for PostgreSQL 16 Materialized View: Gov_Dashboard (§5.7.2 & §5.8.5)
GOV_DASHBOARD_MV_SQL = """
CREATE MATERIALIZED VIEW IF NOT EXISTS "Gov_Dashboard" AS
SELECT
    jv.region AS region,
    jv.sector AS sector,
    COUNT(DISTINCT js.id) AS total_jobseekers,
    COUNT(DISTINCT jv.id) AS open_vacancies,
    ROUND(AVG(1.0 - COALESCE(mr.score, 0.65))::numeric * 100, 2) AS avg_skill_gap_pct,
    NOW() AS refreshed_at
FROM "JobVacancy" jv
LEFT JOIN "Match_Result" mr ON mr.vacancy_id = jv.id
LEFT JOIN "JobSeeker" js ON js.id = mr.jobseeker_id
GROUP BY jv.region, jv.sector
HAVING COUNT(DISTINCT js.id) >= 10;

CREATE UNIQUE INDEX IF NOT EXISTS idx_gov_dashboard_reg_sec
ON "Gov_Dashboard" (region, sector);
"""
