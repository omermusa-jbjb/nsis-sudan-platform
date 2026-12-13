"""
Group 2 Physical Database Tables (cont. §5.8.3 - Table 5.10):
11. TrainingProgram
12. TrainingProgram_Skill
13. Certificate (merges JobSeeker_Certificate directly via jobseeker_id as refined in §5.7.2)
"""
from django.db import models
from django.db.models import Q
from core.crypto import uuid7


class TrainingProgram(models.Model):
    """Table 11: TrainingProgram (National training catalog linked to approved TrainingCenter)."""

    MODE_CHOICES = [
        ("onsite", "حضوري"),
        ("online", "إلكتروني عن بعد"),
        ("hybrid", "مدمج"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    center = models.ForeignKey(
        "accounts.TrainingCenter",
        on_delete=models.CASCADE,
        related_name="programs",
        db_column="center_id",
    )
    title = models.CharField(max_length=180)
    title_en = models.CharField(max_length=180, blank=True, default="")
    specialization = models.CharField(max_length=60, blank=True, default="", db_index=True)
    duration_weeks = models.PositiveSmallIntegerField(default=2)
    duration_hours = models.PositiveSmallIntegerField(default=12)
    mode = models.CharField(max_length=16, choices=MODE_CHOICES, default="onsite")
    region = models.CharField(max_length=80, default="الخرطوم")
    cost_band = models.CharField(max_length=40, default="مجاني مدعوم")
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "TrainingProgram"
        constraints = [
            models.CheckConstraint(
                check=Q(mode__in=["onsite", "online", "hybrid"]),
                name="chk_program_mode",
            ),
        ]

    def __str__(self):
        return self.title


class TrainingProgram_Skill(models.Model):
    """Table 12: TrainingProgram_Skill (Skills covered by a training program and target level gained)."""

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    program = models.ForeignKey(
        TrainingProgram,
        on_delete=models.CASCADE,
        related_name="program_skills",
        db_column="program_id",
    )
    skill = models.ForeignKey(
        "assessments.Skill",
        on_delete=models.CASCADE,
        related_name="training_programs",
        db_column="skill_id",
    )
    level_gained = models.PositiveSmallIntegerField(default=3)

    class Meta:
        db_table = "TrainingProgram_Skill"
        constraints = [
            models.UniqueConstraint(
                fields=["program", "skill"], name="uq_program_skill"
            ),
            models.CheckConstraint(
                check=Q(level_gained__gte=1) & Q(level_gained__lte=5),
                name="chk_program_skill_level_1_5",
            ),
        ]


class Certificate(models.Model):
    """
    Table 13: Certificate (Digital skill badge & QR verification code;
    merges analytical JobSeeker_Certificate directly via jobseeker_id;
    revoked via revoked_at without physical deletion).
    """

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    jobseeker = models.ForeignKey(
        "accounts.JobSeeker",
        on_delete=models.CASCADE,
        related_name="certificates",
        db_column="jobseeker_id",
    )
    skill = models.ForeignKey(
        "assessments.Skill",
        on_delete=models.CASCADE,
        related_name="certificates",
        db_column="skill_id",
    )
    issuer = models.ForeignKey(
        "accounts.TrainingCenter",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="issued_certificates",
        db_column="issuer_id",
    )
    level = models.PositiveSmallIntegerField(default=3)
    code = models.CharField(max_length=32, unique=True, db_index=True)
    issued_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "Certificate"
        indexes = [
            models.Index(fields=["jobseeker"], name="idx_certificate_jobseeker"),
        ]

    @property
    def is_valid(self) -> bool:
        return self.revoked_at is None

    def qr_payload(self) -> str:
        return f"https://skills.gov.sd/verify/{self.code}"
