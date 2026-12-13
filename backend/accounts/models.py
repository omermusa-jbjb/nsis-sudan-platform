"""
Group 1 Physical Database Tables (§5.8.2 - Table 5.9) + Consent (§5.8.4 - Table 5.11):
1. User
2. JobSeeker
3. Employer
4. TrainingCenter
5. Attestation
6. OTP_Code
+ Consent (User informed consents per purpose)
"""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.db.models import F, Q
from core.crypto import EncryptedTextField, uuid7


class UserManager(BaseUserManager):
    def create_user(self, phone: str, password: str | None = None, **extra_fields):
        if not phone:
            raise ValueError("رقم الهاتف حقل إلزامي.")
        email = extra_fields.get("email")
        if email:
            extra_fields["email"] = self.normalize_email(email)
        user = self.model(phone=phone, **extra_fields)
        if password:
            user.set_password(password)
            user.password_hash = user.password
        else:
            user.set_unusable_password()
            user.password_hash = user.password
        user.save(using=self._db)
        return user

    def create_superuser(self, phone: str, password: str, **extra_fields):
        extra_fields.setdefault("role", "admin")
        extra_fields.setdefault("is_verified", True)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(phone=phone, password=password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Table 1: User (Accounts, Argon2 password hash, 6 roles, verification method)."""

    ROLE_CHOICES = [
        ("jobseeker", "باحث عن عمل"),
        ("employer", "صاحب عمل"),
        ("trainer", "مركز تدريب"),
        ("attestor", "مرشد مجتمعي معتمد"),
        ("analyst", "محلل حكومي"),
        ("admin", "مدير النظام"),
    ]
    VERIFICATION_CHOICES = [
        ("none", "غير متحقق"),
        ("sudapass", "سوداباس (OIDC)"),
        ("otp", "رمز التحقق الهاتفي (OTP)"),
        ("attestation", "تزكية مجتمعية"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    phone = models.CharField(max_length=25, unique=True, db_index=True)
    email = models.EmailField(max_length=150, unique=True, null=True, blank=True)
    password_hash = models.CharField(max_length=255, blank=True, default="")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="jobseeker", db_index=True)
    is_verified = models.BooleanField(default=False)
    verification_method = models.CharField(
        max_length=20, choices=VERIFICATION_CHOICES, default="none"
    )
    national_id_verified = models.CharField(max_length=40, null=True, blank=True)
    region = models.CharField(max_length=80, default="الخرطوم")
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    deletion_requested_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        db_table = "User"
        constraints = [
            models.CheckConstraint(
                check=Q(role__in=["jobseeker", "employer", "trainer", "attestor", "analyst", "admin"]),
                name="chk_user_role_valid",
            ),
        ]
        indexes = [
            models.Index(fields=["role"], name="idx_user_role"),
        ]

    def save(self, *args, **kwargs):
        if self.password:
            self.password_hash = self.password
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.phone} ({self.role})"


class JobSeeker(models.Model):
    """
    Table 2: JobSeeker (1:1 with User; sensitive fields full_name, birth_year, is_displaced
    encrypted at field level with AES-256-GCM; gender stored for fairness audit only).
    """

    INTERNET_CHOICES = [
        ("good", "اتصال مستقر"),
        ("intermittent", "متقطع / ضعيف"),
        ("offline_ussd", "هاتف أساسي (USSD/SMS فقط)"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="jobseeker_profile", db_column="user_id"
    )
    full_name = EncryptedTextField()
    birth_year = EncryptedTextField(null=True, blank=True)
    gender = models.CharField(max_length=16, default="unspecified")
    education_level = models.CharField(max_length=50, default="بكالوريوس")
    years_experience = models.PositiveSmallIntegerField(default=0)
    is_displaced = EncryptedTextField(default="false")
    electricity_access = models.BooleanField(default=True)
    internet_access = models.CharField(
        max_length=25, choices=INTERNET_CHOICES, default="intermittent"
    )
    languages = models.JSONField(default=list, blank=True)
    bio = models.TextField(blank=True, default="")
    university = models.CharField(max_length=160, blank=True, default="")
    specialization = models.CharField(max_length=60, db_index=True, default="computer_science")

    class Meta:
        db_table = "JobSeeker"

    @property
    def is_displaced_bool(self) -> bool:
        return str(self.is_displaced).lower() in ("true", "1", "yes", "نعم")

    @property
    def birth_year_int(self) -> int | None:
        try:
            return int(str(self.birth_year)) if self.birth_year else None
        except (ValueError, TypeError):
            return None

    def __str__(self):
        return f"JobSeeker({self.full_name})"


class Employer(models.Model):
    """Table 3: Employer (1:1 with User; requires admin approval before posting vacancies)."""

    SIZE_CHOICES = [
        ("small", "صغيرة (1-49)"),
        ("medium", "متوسطة (50-249)"),
        ("large", "كبيرة (250+)"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="employer_profile", db_column="user_id"
    )
    org_name = models.CharField(max_length=160)
    sector = models.CharField(max_length=80)
    region = models.CharField(max_length=80, default="الخرطوم")
    size_band = models.CharField(max_length=20, choices=SIZE_CHOICES, default="medium")
    is_approved = models.BooleanField(default=False)

    class Meta:
        db_table = "Employer"

    def __str__(self):
        return self.org_name


class TrainingCenter(models.Model):
    """Table 4: TrainingCenter (1:1 with User; unique accreditation_no; issues certificates)."""

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="training_center_profile", db_column="user_id"
    )
    name = models.CharField(max_length=160)
    region = models.CharField(max_length=80, default="الخرطوم")
    accreditation_no = models.CharField(max_length=64, unique=True)
    is_approved = models.BooleanField(default=False)

    class Meta:
        db_table = "TrainingCenter"

    def __str__(self):
        return f"{self.name} ({self.accreditation_no})"


class Attestation(models.Model):
    """
    Table 5: Attestation (Community/Peer attestation for identity or informal skill;
    CHECK attestor_id != subject_id prevents self-attestation).
    """

    KIND_CHOICES = [
        ("identity", "تزكية هوية"),
        ("skill", "تزكية مهارة حرفية"),
    ]
    STATUS_CHOICES = [
        ("pending", "قيد المراجعة"),
        ("approved", "معتمدة"),
        ("rejected", "مرفوضة"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    attestor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="issued_attestations",
        db_column="attestor_id",
    )
    subject = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="received_attestations",
        db_column="subject_id",
    )
    kind = models.CharField(max_length=20, choices=KIND_CHOICES)
    skill = models.ForeignKey(
        "assessments.Skill",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="attestations",
        db_column="skill_id",
    )
    skill_level = models.PositiveSmallIntegerField(default=3)
    evidence_note = models.TextField(blank=True, default="")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "Attestation"
        constraints = [
            models.CheckConstraint(
                check=Q(kind__in=["identity", "skill"]),
                name="chk_attestation_kind",
            ),
            models.CheckConstraint(
                check=~Q(attestor=F("subject")),
                name="chk_no_self_attestation",
            ),
            models.CheckConstraint(
                check=Q(status__in=["pending", "approved", "rejected"]),
                name="chk_attestation_status",
            ),
        ]


class OTP_Code(models.Model):
    """Table 6: OTP_Code (Hashed OTP, 10-minute expiry, max 5 attempts)."""

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    phone = models.CharField(max_length=25, db_index=True)
    code_hash = models.CharField(max_length=255)
    purpose = models.CharField(max_length=32, default="register")
    expires_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)
    consumed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "OTP_Code"


class Consent(models.Model):
    """
    Table 22: Consent (Explicit separate user consent per purpose: matching, training, analytics;
    supports withdrawal via revoked_at - NFR-10 & Table 5.11).
    """

    PURPOSE_CHOICES = [
        ("matching", "المطابقة الوظيفية وعرض الملف المقنّع"),
        ("training", "توصيات المسارات والبرامج التدريبية"),
        ("analytics", "الإحصاءات الوطنية المجمعة وتدقيق العدالة"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="consents", db_column="user_id"
    )
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES)
    granted_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "Consent"
        constraints = [
            models.CheckConstraint(
                check=Q(purpose__in=["matching", "training", "analytics"]),
                name="chk_consent_purpose",
            ),
        ]

    @property
    def is_active_consent(self) -> bool:
        return self.revoked_at is None
