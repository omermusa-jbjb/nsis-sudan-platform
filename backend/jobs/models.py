"""
Group 3 Physical Database Tables (§5.8.4 - Table 5.11):
14. JobVacancy
15. JobVacancy_Skill
17. CandidateAlias (Blind Screening & Contact Request State Machine)
"""
from django.db import models
from django.db.models import Q
from core.crypto import uuid7


class JobVacancy(models.Model):
    """Table 14: JobVacancy (Employer job postings with status, region, sector composite index)."""

    STATUS_CHOICES = [
        ("draft", "مسودة"),
        ("open", "مفتوحة للتقديم"),
        ("closed", "مغلقة"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    employer = models.ForeignKey(
        "accounts.Employer",
        on_delete=models.CASCADE,
        related_name="vacancies",
        db_column="employer_id",
    )
    title = models.CharField(max_length=180)
    title_en = models.CharField(max_length=180, blank=True, default="")
    description = models.TextField(blank=True, default="")
    description_en = models.TextField(blank=True, default="")
    region = models.CharField(max_length=80, default="الخرطوم")
    sector = models.CharField(max_length=80)
    specialization = models.CharField(max_length=60, blank=True, default="", db_index=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="open")
    published_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "JobVacancy"
        constraints = [
            models.CheckConstraint(
                check=Q(status__in=["draft", "open", "closed"]),
                name="chk_vacancy_status",
            ),
        ]
        indexes = [
            models.Index(
                fields=["status", "region", "sector"],
                name="idx_vacancy_status_reg_sec",
            ),
        ]

    def __str__(self):
        return f"{self.title} - {self.employer.org_name}"


class JobVacancy_Skill(models.Model):
    """
    Table 15: JobVacancy_Skill (Required skills for a vacancy with relative weight 0-1
    and is_mandatory flag for non-compensatory mandatory skill alerts - §5.10.2).
    """

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    vacancy = models.ForeignKey(
        JobVacancy,
        on_delete=models.CASCADE,
        related_name="required_skills",
        db_column="vacancy_id",
    )
    skill = models.ForeignKey(
        "assessments.Skill",
        on_delete=models.CASCADE,
        related_name="vacancy_requirements",
        db_column="skill_id",
    )
    required_level = models.PositiveSmallIntegerField(default=3)
    weight = models.DecimalField(max_digits=4, decimal_places=2, default=0.50)
    is_mandatory = models.BooleanField(default=False)

    class Meta:
        db_table = "JobVacancy_Skill"
        constraints = [
            models.UniqueConstraint(
                fields=["vacancy", "skill"], name="uq_vacancy_skill"
            ),
            models.CheckConstraint(
                check=Q(required_level__gte=1) & Q(required_level__lte=5),
                name="chk_vac_skill_req_level_1_5",
            ),
            models.CheckConstraint(
                check=Q(weight__gt=0) & Q(weight__lte=1),
                name="chk_vac_skill_weight_0_1",
            ),
        ]


class CandidateAlias(models.Model):
    """
    Table 17: CandidateAlias (Blind screening alias_code per (jobseeker, vacancy)
    and state machine for identity reveal: none -> requested -> accepted | rejected - §5.6.4).
    """

    CONTACT_STATUS_CHOICES = [
        ("none", "مقنّع (لم يُطلب الكشف)"),
        ("requested", "بانتظار موافقة المرشح"),
        ("accepted", "تمت الموافقة وكشف الهوية"),
        ("rejected", "رفض المرشح كشف الهوية"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    alias_code = models.CharField(max_length=24, unique=True, db_index=True)
    jobseeker = models.ForeignKey(
        "accounts.JobSeeker",
        on_delete=models.CASCADE,
        related_name="aliases",
        db_column="jobseeker_id",
    )
    vacancy = models.ForeignKey(
        JobVacancy,
        on_delete=models.CASCADE,
        related_name="candidate_aliases",
        db_column="vacancy_id",
    )
    interest_expressed = models.BooleanField(default=False)
    contact_status = models.CharField(
        max_length=16, choices=CONTACT_STATUS_CHOICES, default="none"
    )
    requested_at = models.DateTimeField(null=True, blank=True)
    decided_at = models.DateTimeField(null=True, blank=True)
    revealed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "CandidateAlias"
        constraints = [
            models.UniqueConstraint(
                fields=["jobseeker", "vacancy"], name="uq_alias_jobseeker_vacancy"
            ),
            models.CheckConstraint(
                check=Q(contact_status__in=["none", "requested", "accepted", "rejected"]),
                name="chk_alias_contact_status",
            ),
        ]
