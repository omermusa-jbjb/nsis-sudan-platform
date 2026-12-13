"""
Group 2 Physical Database Tables (§5.8.3 - Table 5.10):
7. Skill
8. JobSeeker_Skill
9. Assessment
10. JobSeeker_Assessment
"""
from django.db import models
from django.db.models import Q
from core.crypto import uuid7


class Skill(models.Model):
    """
    Table 7: Skill (National Skills Catalog; parent_id self-FK for hierarchy;
    is_informal for vocational/craft skills; indexed on name_ar).
    """

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    code = models.CharField(max_length=80, blank=True, default="", db_index=True)
    name_ar = models.CharField(max_length=140, db_index=True)
    name_en = models.CharField(max_length=140, blank=True, default="")
    category = models.CharField(max_length=80, db_index=True)
    specialization = models.CharField(max_length=60, blank=True, default="", db_index=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="subskills",
        db_column="parent_id",
    )
    is_informal = models.BooleanField(default=False)
    description = models.TextField(blank=True, default="")

    class Meta:
        db_table = "Skill"
        indexes = [
            models.Index(fields=["name_ar"], name="idx_skill_name_ar"),
        ]

    def __str__(self):
        return f"{self.name_ar} ({self.category})"


class JobSeeker_Skill(models.Model):
    """
    Table 8: JobSeeker_Skill (M:N join table with UUIDv7 PK + UQ(jobseeker_id, skill_id);
    CHECK level BETWEEN 1 AND 5; source IN ('self','assessed','certified','attested')).
    """

    SOURCE_CHOICES = [
        ("self", "إقرار ذاتي"),
        ("assessed", "تقييم عملي"),
        ("certified", "شهادة مركز معتمد"),
        ("attested", "تزكية مرشد معتمد"),
    ]
    VERIFICATION_STATUS_CHOICES = [
        ("unverified", "إقرار ذاتي غير موثق"),
        ("assessed", "مقيّمة عملياً"),
        ("certified", "موثقة بشهادة"),
        ("attested", "موثقة بتزكية"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    jobseeker = models.ForeignKey(
        "accounts.JobSeeker",
        on_delete=models.CASCADE,
        related_name="skills",
        db_column="jobseeker_id",
    )
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name="jobseeker_skills",
        db_column="skill_id",
    )
    level = models.PositiveSmallIntegerField(default=1)
    years = models.PositiveSmallIntegerField(default=0)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="self")
    verification_status = models.CharField(
        max_length=25, choices=VERIFICATION_STATUS_CHOICES, default="unverified"
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "JobSeeker_Skill"
        constraints = [
            models.UniqueConstraint(
                fields=["jobseeker", "skill"], name="uq_jobseeker_skill"
            ),
            models.CheckConstraint(
                check=Q(level__gte=1) & Q(level__lte=5),
                name="chk_js_skill_level_1_5",
            ),
            models.CheckConstraint(
                check=Q(source__in=["self", "assessed", "certified", "attested"]),
                name="chk_js_skill_source",
            ),
        ]
        indexes = [
            models.Index(fields=["skill", "level"], name="idx_js_skill_level"),
        ]


class Assessment(models.Model):
    """
    Table 9: Assessment (Practical, quiz, or project assessment with JSONB content & rubric).
    """

    TYPE_CHOICES = [
        ("practical", "تقييم أداء عملي / محاكاة"),
        ("quiz", "اختبار معرفي تطبيقي"),
        ("project", "مشروع عملي ميداني"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name="assessments",
        db_column="skill_id",
    )
    title = models.CharField(max_length=180)
    title_ar = models.CharField(max_length=180, blank=True, default="")
    title_en = models.CharField(max_length=180, blank=True, default="")
    specialization = models.CharField(max_length=60, blank=True, default="", db_index=True)
    is_attestation = models.BooleanField(default=False)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="practical")
    duration_min = models.PositiveSmallIntegerField(default=15)
    pass_mark = models.DecimalField(max_digits=5, decimal_places=2, default=60.00)
    content = models.JSONField(default=dict)
    version = models.PositiveSmallIntegerField(default=1)
    is_published = models.BooleanField(default=True)

    class Meta:
        db_table = "Assessment"
        constraints = [
            models.CheckConstraint(
                check=Q(type__in=["practical", "quiz", "project"]),
                name="chk_assessment_type",
            ),
        ]

    def __str__(self):
        return f"{self.title} (v{self.version})"


class JobSeeker_Assessment(models.Model):
    """
    Table 10: JobSeeker_Assessment (Assessment attempts; supports offline creation with UUIDv7;
    strictly re-graded on the server upon submission or sync).
    """

    STATUS_CHOICES = [
        ("started", "قيد التنفيذ"),
        ("submitted", "تم التسليم"),
        ("graded", "مصحح ومعتمد"),
        ("expired", "انتهى الوقت"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    jobseeker = models.ForeignKey(
        "accounts.JobSeeker",
        on_delete=models.CASCADE,
        related_name="assessment_attempts",
        db_column="jobseeker_id",
    )
    assessment = models.ForeignKey(
        Assessment,
        on_delete=models.CASCADE,
        related_name="attempts",
        db_column="assessment_id",
    )
    attempt_number = models.PositiveSmallIntegerField(default=1)
    score = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="started")
    answers = models.JSONField(default=dict, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    graded_by = models.CharField(max_length=60, default="server_rubric_engine")

    class Meta:
        db_table = "JobSeeker_Assessment"
        constraints = [
            models.UniqueConstraint(
                fields=["jobseeker", "assessment", "attempt_number"],
                name="uq_js_assessment_attempt",
            ),
            models.CheckConstraint(
                check=Q(score__gte=0) & Q(score__lte=100),
                name="chk_js_assessment_score_0_100",
            ),
        ]
        indexes = [
            models.Index(
                fields=["jobseeker", "-submitted_at"],
                name="idx_js_assess_submitted",
            ),
        ]
