"""
Group 3 Physical Database Tables (cont. §5.8.4 - Table 5.11):
16. Match_Result (Physical table for analytical Recommendation; includes XAI explanation & appeal state machine)
"""
from django.conf import settings
from django.db import models
from django.db.models import Q
from core.crypto import uuid7


class Match_Result(models.Model):
    """
    Table 16: Match_Result (Physical implementation of Recommendation;
    stores score, calibrated confidence, JSONB explanation, model_version,
    and appeal state machine: NULL -> pending -> upheld | overturned - §5.6.4).
    """

    APPEAL_STATUS_CHOICES = [
        ("pending", "قيد المراجعة البشرية"),
        ("upheld", "تأييد التوصية"),
        ("overturned", "إبطال التوصية وتعديل القرار"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    jobseeker = models.ForeignKey(
        "accounts.JobSeeker",
        on_delete=models.CASCADE,
        related_name="match_results",
        db_column="jobseeker_id",
    )
    vacancy = models.ForeignKey(
        "jobs.JobVacancy",
        on_delete=models.CASCADE,
        related_name="match_results",
        db_column="vacancy_id",
    )
    score = models.DecimalField(max_digits=5, decimal_places=4, default=0.0000)
    confidence = models.DecimalField(max_digits=5, decimal_places=4, default=0.0000)
    explanation = models.JSONField(default=dict)
    model_version = models.CharField(max_length=40, default="rule-calibrated-v1.0")
    appeal_status = models.CharField(
        max_length=16, choices=APPEAL_STATUS_CHOICES, null=True, blank=True, default=None
    )
    appeal_note = models.TextField(blank=True, default="")
    appealed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "Match_Result"
        constraints = [
            models.UniqueConstraint(
                fields=["jobseeker", "vacancy", "model_version"],
                name="uq_match_js_vacancy_model",
            ),
            models.CheckConstraint(
                check=Q(appeal_status__isnull=True)
                | Q(appeal_status__in=["pending", "upheld", "overturned"]),
                name="chk_match_appeal_status",
            ),
        ]
        indexes = [
            models.Index(
                fields=["vacancy", "-score"], name="idx_match_vacancy_score"
            ),
            models.Index(fields=["jobseeker"], name="idx_match_jobseeker"),
        ]

    def meets_threshold(self) -> bool:
        return float(self.confidence) >= float(
            getattr(settings, "CONFIDENCE_THRESHOLD", 0.85)
        )
