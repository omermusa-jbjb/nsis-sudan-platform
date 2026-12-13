"""
Views and Domain Services for `accounts` App (§5.3.3, §5.5.1 UC-01, §5.8.6, §5.9.1 Table 5.13):
- POST /api/v1/auth/register (Registration + Informed Consent + OTP / SudaPass initiation)
- POST /api/v1/auth/login (Password or OTP authentication)
- POST /api/v1/auth/otp/verify (Verify 6-digit OTP within 10m & max 5 attempts)
- GET  /api/v1/auth/sudapass/callback (SudaPass OIDC callback & automatic OTP fallback)
- POST /api/v1/auth/token/refresh (JWT token rotation)
- POST /api/v1/attestations (Request or grant community/peer attestation UC-18)
- PATCH /api/v1/attestations/{id}/decide (Attestor approves/rejects identity or informal skill)
- GET, PUT /api/v1/me/consents (Separate informed consents per purpose: matching, training, analytics)
- GET, PATCH /api/v1/me/profile (Profile view & Right to Rectification)
- DELETE /api/v1/me/account (Right to Erasure: immediate deactivation & PII anonymization within 30d)
- GET, PATCH /api/v1/admin/users/{id}/approval (Admin approval of Employers, TrainingCenters, Attestors)
"""
from datetime import timedelta
import hashlib
import hmac
import re
import secrets
import threading
import time
from django.conf import settings
from django.core.cache import cache
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from core.ratelimit import check_rate_limit, rate_limit_response

from accounts.authentication import (
    RolePermission,
    _password_fingerprint,
    decode_jwt_token,
    generate_jwt_pair,
    record_audit_log,
    revoke_jwt_jti,
)
from accounts.models import (
    Attestation,
    Consent,
    Employer,
    JobSeeker,
    OTP_Code,
    TrainingCenter,
    User,
)
from assessments.models import JobSeeker_Skill, Skill
from core.catalog import is_valid_specialization
from sync.models import Notification


def _hash_otp(code: str, phone: str = "") -> str:
    """Compute keyed HMAC-SHA256 digest of OTP bound to phone and SECRET_KEY."""
    msg = f"{phone}:{code}".encode("utf-8") if phone else code.encode("utf-8")
    return hmac.new(settings.SECRET_KEY.encode("utf-8"), msg, hashlib.sha256).hexdigest()


_SUDAPASS_AUTH_CODES: dict[str, tuple[str, float]] = {}
_SUDAPASS_LOCK = threading.Lock()


def _issue_sudapass_code(phone: str) -> str:
    """Issue a high-entropy single-use SudaPass authorization code bound to phone (10m TTL)."""
    raw_code = f"SP-AUTH-{secrets.token_hex(12).upper()}"
    digest = hmac.new(
        settings.SECRET_KEY.encode("utf-8"),
        f"{phone}:{raw_code}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    with _SUDAPASS_LOCK:
        _SUDAPASS_AUTH_CODES[phone] = (digest, time.time() + 600)
    return raw_code


def _verify_and_consume_sudapass_code(phone: str, code: str) -> bool:
    """Verify and consume single-use SudaPass authorization code in constant time."""
    if not phone or not code:
        return False
    with _SUDAPASS_LOCK:
        entry = _SUDAPASS_AUTH_CODES.pop(phone, None)
    if not entry:
        return False
    stored_digest, expires_at = entry
    if time.time() > expires_at:
        return False
    expected = hmac.new(
        settings.SECRET_KEY.encode("utf-8"),
        f"{phone}:{code}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, stored_digest)


def issue_otp_code(phone: str, purpose: str = "register", fixed_code: str | None = None) -> tuple[OTP_Code, str]:
    """Generate a 6-digit OTP valid for 10 minutes with max 5 attempts (§5.8.2 Table 5.9)."""
    raw_code = fixed_code or f"{secrets.randbelow(900000) + 100000:06d}"
    otp_obj = OTP_Code.objects.create(
        phone=phone,
        code_hash=_hash_otp(raw_code, phone),
        purpose=purpose,
        expires_at=timezone.now() + timedelta(minutes=10),
        attempts=0,
    )
    return otp_obj, raw_code


class RegisterView(APIView):
    """
    UC-01: POST /api/v1/auth/register
    Creates an unverified account, stores explicit informed consents (Consent table),
    creates the role profile (JobSeeker / Employer / TrainingCenter),
    and initiates verification via SudaPass OIDC or SMS OTP fallback.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        allowed, retry_after = check_rate_limit(request, "auth_register", limit=15, window_seconds=300)
        if not allowed:
            return rate_limit_response(retry_after)
        data = request.data
        phone = str(data.get("phone", "")).strip()
        if not phone:
            return Response(
                {"code": "VALIDATION_ERROR", "message": "رقم الهاتف مطلوب للتسجيل."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if User.objects.filter(phone=phone).exists():
            return Response(
                {
                    "code": "CONFLICT",
                    "message": "رقم الهاتف مسجل مسبقاً. يرجى تسجيل الدخول.",
                },
                status=status.HTTP_409_CONFLICT,
            )

        role = data.get("role", "jobseeker")
        # Privilege-escalation guard: privileged roles (admin/analyst/attestor) are provisioned by admins only
        if role not in ("jobseeker", "employer", "trainer"):
            return Response(
                {"code": "VALIDATION_ERROR", "message": "الدور المحدد غير صالح للتسجيل الذاتي."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        university = str(data.get("university", "")).strip()[:160]
        specialization = str(data.get("specialization") or "computer_science").strip()
        if role == "jobseeker" and not is_valid_specialization(specialization):
            return Response(
                {"code": "VALIDATION_ERROR", "message": "التخصص المحدد غير صالح."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        password = data.get("password") or secrets.token_urlsafe(24)
        region = data.get("region", "الخرطوم")
        email = data.get("email") or None

        user = User.objects.create_user(
            phone=phone,
            password=password,
            email=email,
            role=role,
            region=region,
            is_verified=False,
            verification_method="none",
        )

        # Create role-specific profile
        if role == "jobseeker":
            js_profile = JobSeeker.objects.create(
                user=user,
                full_name=data.get("full_name", "باحث عن عمل"),
                birth_year=str(data.get("birth_year", "1998")),
                gender=data.get("gender", "unspecified"),
                education_level=data.get("education_level", "بكالوريوس"),
                years_experience=int(data.get("years_experience", 0)),
                is_displaced=str(data.get("is_displaced", False)).lower(),
                electricity_access=bool(data.get("electricity_access", True)),
                internet_access=data.get("internet_access", "intermittent"),
                languages=data.get("languages", ["العربية"]),
                bio=data.get("bio", ""),
                university=university,
                specialization=specialization,
            )
            # Auto-assign domain-matched initial skills for the chosen specialization
            starter_skills = list(Skill.objects.filter(specialization=specialization).order_by("name_ar")[:3])
            for sk in starter_skills:
                JobSeeker_Skill.objects.get_or_create(
                    jobseeker=js_profile,
                    skill=sk,
                    defaults={
                        "level": 2,
                        "years": 0,
                        "source": "self",
                        "verification_status": "unverified",
                    },
                )
        elif role == "employer":
            Employer.objects.create(
                user=user,
                org_name=data.get("org_name", "شركة وطنية"),
                sector=data.get("sector", "الهندسة والإنشاءات"),
                region=region,
                size_band=data.get("size_band", "medium"),
                is_approved=False,
            )
        elif role == "trainer":
            TrainingCenter.objects.create(
                user=user,
                name=data.get("center_name", "مركز التدريب المهني"),
                region=region,
                accreditation_no=data.get("accreditation_no", f"ACC-{secrets.token_hex(3).upper()}"),
                is_approved=False,
            )

        # Record separate informed consents (NFR-10)
        consents_input = data.get("consents", ["matching", "training", "analytics"])
        for purpose in consents_input:
            if purpose in ("matching", "training", "analytics"):
                Consent.objects.create(user=user, purpose=purpose)

        # Check preferred verification channel: sudapass vs otp
        preferred_channel = data.get("verification_channel", "otp")
        sudapass_available = bool(data.get("sudapass_available", True))

        if preferred_channel == "sudapass" and sudapass_available:
            auth_code = _issue_sudapass_code(phone)
            record_audit_log(
                actor=user,
                action="REGISTER_INIT_SUDAPASS",
                target_type="User",
                target_id=str(user.id),
                details={"phone": phone, "role": role},
                request=request,
            )
            return Response(
                {
                    "status": "pending_sudapass",
                    "message": "تم إنشاء الحساب. جاري التحويل إلى بوابة سوداباس (OpenID Connect)...",
                    "user_id": str(user.id),
                    "university": university if role == "jobseeker" else "",
                    "specialization": specialization if role == "jobseeker" else "",
                    "sudapass_authorize_url": f"/api/v1/auth/sudapass/callback?code={auth_code}&phone={phone}",
                    "sudapass_code": auth_code,
                },
                status=status.HTTP_201_CREATED,
            )

        # Automatic fallback to SMS OTP if SudaPass is unavailable or OTP selected (UC-01 Alt A)
        _, raw_otp = issue_otp_code(phone=phone, purpose="register")
        Notification.objects.create(
            user=user,
            channel="sms",
            template="otp_verification",
            payload={"text": f"رمزك {raw_otp}. صالح لمدة 10 دقائق."},
            status="sent",
        )
        record_audit_log(
            actor=user,
            action="REGISTER_INIT_OTP",
            target_type="User",
            target_id=str(user.id),
            details={"phone": phone, "role": role, "fallback": preferred_channel == "sudapass"},
            request=request,
        )
        resp_body = {
            "status": "pending_otp",
            "message": "تم إنشاء الحساب وإرسال رمز التحقق (OTP) عبر رسالة نصية قصيرة.",
            "user_id": str(user.id),
            "phone": phone,
            "university": university if role == "jobseeker" else "",
            "specialization": specialization if role == "jobseeker" else "",
        }
        if getattr(settings, "ALLOW_DEV_OTP_PREVIEW", False):
            resp_body["dev_otp_preview"] = raw_otp  # Local dev simulator only
        return Response(resp_body, status=status.HTTP_201_CREATED)


# Brute-force rate limiter store per phone/IP (Cloudflare API Shield / OWASP API2 protection)
_FAILED_LOGIN_TRACKER: dict[str, list] = {}

_PWD_OK_TTL_SECONDS = 300
_ARGON2_SLOTS = threading.BoundedSemaphore(3)
_USER_LOGIN_LOCKS: dict[str, threading.Lock] = {}
_USER_LOGIN_LOCKS_GUARD = threading.Lock()


def _get_user_login_lock(phone: str) -> threading.Lock:
    with _USER_LOGIN_LOCKS_GUARD:
        lock = _USER_LOGIN_LOCKS.get(phone)
        if lock is None:
            lock = threading.Lock()
            _USER_LOGIN_LOCKS[phone] = lock
        return lock


def _verify_password_cached(user, password: str) -> bool:
    """
    Argon2 verification with a short-lived positive cache (5 min) so repeated successful logins
    of the same credentials do not burn CPU. The cache key is an HMAC over (user id, stored hash, password),
    so it is invalidated automatically whenever the password hash changes and never stores the password.
    Failed attempts are never cached and always run the full Argon2 check.
    """
    import hmac as _hmac
    from django.conf import settings as dj_settings
    from django.core.cache import cache as dj_cache

    material = f"{user.id}|{user.password}|{password}".encode("utf-8")
    key = "pwok_" + _hmac.new(dj_settings.SECRET_KEY.encode("utf-8"), material, hashlib.sha256).hexdigest()
    if dj_cache.get(key):
        return True
    # Serialize concurrent verifications for the same user so a burst of logins computes Argon2 once
    with _get_user_login_lock(str(user.id)):
        if dj_cache.get(key):
            return True
        with _ARGON2_SLOTS:
            if dj_cache.get(key):
                return True
            if user.check_password(password):
                dj_cache.set(key, True, timeout=_PWD_OK_TTL_SECONDS)
                return True
    return False


class LoginView(APIView):
    """POST /api/v1/auth/login — Authenticate with phone & password (Argon2) with brute-force protection."""

    permission_classes = [AllowAny]

    def post(self, request):
        phone = str(request.data.get("phone", "")).strip()
        password = request.data.get("password")
        now = timezone.now()

        # Clean attempts older than 5 minutes
        attempts = [ts for ts in _FAILED_LOGIN_TRACKER.get(phone, []) if (now - ts).total_seconds() < 300]
        _FAILED_LOGIN_TRACKER[phone] = attempts

        if len(attempts) >= 5:
            record_audit_log(
                actor=None,
                action="LOGIN_LOCKED_BRUTE_FORCE",
                target_type="User",
                target_id=phone,
                details={"reason": "5 failed password attempts within 5 minutes"},
                request=request,
            )
            return Response(
                {
                    "code": "RATE_LIMITED",
                    "message": "تم قفل المحاولة مؤقتاً لمدة 5 دقائق بسبب 5 محاولات خاطئة متتالية لكلمة المرور.",
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        user_cache_key = f"nsp_login_user_{phone}"
        user = dj_cache.get(user_cache_key) if "dj_cache" in locals() else None
        if user is None:
            from django.core.cache import cache as _c
            user = _c.get(user_cache_key)
            if user is None:
                user = (
                    User.objects.filter(phone=phone, is_active=True)
                    .select_related("jobseeker_profile", "employer_profile", "training_center_profile")
                    .first()
                )
                if user is not None:
                    _c.set(user_cache_key, user, timeout=60)
        if not user or not password or not _verify_password_cached(user, password):
            attempts.append(now)
            _FAILED_LOGIN_TRACKER[phone] = attempts
            remaining = max(0, 5 - len(attempts))
            record_audit_log(
                actor=user,
                action="USER_LOGIN_FAILED",
                target_type="User",
                target_id=phone,
                details={"remaining_attempts": remaining},
                request=request,
            )
            return Response(
                {
                    "code": "UNAUTHORIZED",
                    "message": f"رقم الهاتف أو كلمة المرور غير صحيحة. المحاولات المتبقية قبل القفل المؤقت: {remaining}",
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # Reset failed attempts on success
        _FAILED_LOGIN_TRACKER.pop(phone, None)

        tokens = generate_jwt_pair(user)
        audit_coalesce_key = f"nsp_audit_login_{user.id}"
        if not cache.get(audit_coalesce_key):
            cache.set(audit_coalesce_key, True, timeout=2)
            record_audit_log(
                actor=user,
                action="USER_LOGIN",
                target_type="User",
                target_id=str(user.id),
                request=request,
            )
        return Response(tokens, status=status.HTTP_200_OK)


_DEMO_USERNAME_TO_PHONE = {
    "ahmed_sd": "+249912300001",
    "fatima_sd": "+249912300002",
    "emp_dal": "+249910000004",
    "trainer_koica": "+249910000005",
    "gov_analyst": "+249910000002",
    "attestor_sd": "+249910000003",
    "admin_nsis": "+249910000001",
}


def _validate_strong_ascii_password(pwd: str) -> str | None:
    """Validate >= 8 chars, English ASCII only (no Arabic), uppercase, lowercase, digit, special char."""
    if not pwd or len(pwd) < 8:
        return "كلمة المرور الجديدة يجب أن تتكون من 8 خانات على الأقل."
    if re.search(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]", pwd):
        return "كلمة المرور يجب أن تحتوي على أحرف إنجليزية فقط (بدون أحرف عربية)."
    if not re.search(r"[A-Z]", pwd):
        return "كلمة المرور يجب أن تحتوي على حرف إنجليزي كبير واحد على الأقل (A-Z)."
    if not re.search(r"[a-z]", pwd):
        return "كلمة المرور يجب أن تحتوي على حرف إنجليزي صغير واحد على الأقل (a-z)."
    if not re.search(r"\d", pwd):
        return "كلمة المرور يجب أن تحتوي على رقم واحد على الأقل (0-9)."
    if not re.search(r"[^A-Za-z0-9]", pwd):
        return "كلمة المرور يجب أن تحتوي على رمز خاص واحد على الأقل (!@#$%^&*)."
    return None


class PasswordResetView(APIView):
    """
    POST /api/v1/auth/password-reset
    Smart Hybrid Forgot Password recovery endpoint:
    - Verifies account identifier (phone, username, or national_id) and matching national_id.
    - Accepts verification_method in ('otp', 'biometric').
    - Enforces strong ASCII password policy (>= 8 chars, upper, lower, digit, special, no Arabic chars).
    - Updates Argon2 password hash, clears brute-force lockout tracker, and records Audit_Log.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        data = request.data
        identifier = str(data.get("identifier") or data.get("phone") or data.get("username") or "").strip()
        allowed_ip, retry_after_ip = check_rate_limit(request, "auth_password_reset_ip", limit=5, window_seconds=300)
        if not allowed_ip:
            return rate_limit_response(retry_after_ip)
        if identifier:
            allowed_id, retry_after_id = check_rate_limit(
                request, "auth_password_reset_id", limit=5, window_seconds=300, key_suffix=identifier.lower()
            )
            if not allowed_id:
                return rate_limit_response(retry_after_id)
        national_id = str(data.get("national_id") or "").strip()
        verification_method = str(data.get("verification_method") or "otp").strip().lower()
        new_password = str(data.get("new_password") or "")

        if not identifier:
            return Response(
                {"code": "VALIDATION_ERROR", "message": "يرجى إدخال اسم المستخدم أو رقم الهاتف لتحديد الحساب."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if verification_method not in ("otp", "biometric"):
            return Response(
                {"code": "VALIDATION_ERROR", "message": "طريقة التحقق يجب أن تكون otp أو biometric."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        pwd_error = _validate_strong_ascii_password(new_password)
        if pwd_error:
            return Response(
                {"code": "VALIDATION_ERROR", "message": pwd_error},
                status=status.HTTP_400_BAD_REQUEST,
            )

        lookup_phone = _DEMO_USERNAME_TO_PHONE.get(identifier.lower(), identifier)
        user = (
            User.objects.filter(phone=lookup_phone, is_active=True).first()
            or User.objects.filter(national_id_verified=identifier, is_active=True).first()
            or User.objects.filter(email=identifier, is_active=True).first()
        )
        if not user and data.get("phone"):
            user = User.objects.filter(phone=str(data.get("phone")).strip(), is_active=True).first()

        if not user:
            return Response(
                {"code": "NOT_FOUND", "message": "لم يتم العثور على حساب نشط مطابق للبيانات المدخلة."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Identity binding: an account without a registered national ID cannot be recovered anonymously
        if not user.national_id_verified or not national_id or str(user.national_id_verified).strip() != national_id:
            record_audit_log(
                actor=user,
                action="PASSWORD_RESET_FAILED_NATIONAL_ID_MISMATCH",
                target_type="User",
                target_id=str(user.id),
                details={"verification_method": verification_method},
                request=request,
            )
            return Response(
                {"code": "VALIDATION_ERROR", "message": "الرقم الوطني المدخل غير مطابق للرقم الوطني المسجل في الحساب."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(new_password)
        user.save()

        # Clear brute-force lockout counters and targeted user cache keys without wiping other users' JTI revocations
        _FAILED_LOGIN_TRACKER.pop(user.phone, None)
        _FAILED_LOGIN_TRACKER.pop(identifier, None)
        from django.core.cache import cache as _c
        _c.delete_many([
            f"nsp_auth_user_{user.id}",
            f"nsp_login_user_{user.phone}",
            f"nsp_user_fullname_{user.id}",
        ])

        record_audit_log(
            actor=user,
            action="PASSWORD_RESET_COMPLETED",
            target_type="User",
            target_id=str(user.id),
            details={"verification_method": verification_method},
            request=request,
        )
        return Response(
            {"status": "ok", "message": "تم إعادة تعيين الرقم السري بنجاح"},
            status=status.HTTP_200_OK,
        )


class VerifyOTPView(APIView):
    """
    UC-01: POST /api/v1/auth/otp/verify
    Verifies 6-digit OTP code (10-minute TTL, max 5 attempts) and issues JWT pair.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        allowed, retry_after = check_rate_limit(request, "auth_otp_verify", limit=10, window_seconds=300)
        if not allowed:
            return rate_limit_response(retry_after)
        phone = str(request.data.get("phone", "")).strip()
        code = str(request.data.get("code", "")).strip()

        otp_record = (
            OTP_Code.objects.filter(phone=phone, consumed_at__isnull=True)
            .order_by("-created_at")
            .first()
        )
        if not otp_record:
            return Response(
                {"code": "NOT_FOUND", "message": "لا يوجد رمز تحقق فعال لهذا الرقم."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if otp_record.expires_at < timezone.now():
            return Response(
                {"code": "VALIDATION_ERROR", "message": "انتهت صلاحية رمز التحقق (10 دقائق)."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if otp_record.attempts >= 5:
            return Response(
                {
                    "code": "RATE_LIMITED",
                    "message": "تم تجاوز الحد الأقصى للمحاولات (5 محاولات). يرجى طلب رمز جديد.",
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        otp_record.attempts += 1
        expected_hash = _hash_otp(code, phone)
        legacy_hash = _hash_otp(code)
        if not (
            hmac.compare_digest(otp_record.code_hash, expected_hash)
            or hmac.compare_digest(otp_record.code_hash, legacy_hash)
        ):
            otp_record.save(update_fields=["attempts"])
            return Response(
                {
                    "code": "VALIDATION_ERROR",
                    "message": f"رمز التحقق غير صحيح. المحاولات المتبقية: {5 - otp_record.attempts}",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        otp_record.consumed_at = timezone.now()
        otp_record.save(update_fields=["attempts", "consumed_at"])

        user = get_object_or_404(User, phone=phone)
        user.is_verified = True
        user.verification_method = "otp"
        user.save(update_fields=["is_verified", "verification_method"])

        record_audit_log(
            actor=user,
            action="VERIFY_IDENTITY_OTP",
            target_type="User",
            target_id=str(user.id),
            details={"verification_method": "otp"},
            request=request,
        )
        return Response(generate_jwt_pair(user), status=status.HTTP_200_OK)


class SudaPassCallbackView(APIView):
    """
    UC-01 & FR-09: GET /api/v1/auth/sudapass/callback
    SudaPass OpenID Connect callback simulator.
    If `simulate_outage=true` is passed, automatically falls back to SMS OTP within 10s without data loss.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        allowed, retry_after = check_rate_limit(request, "sudapass_callback", limit=15, window_seconds=300)
        if not allowed:
            return rate_limit_response(retry_after)
        phone = request.query_params.get("phone", "").strip()
        if phone and not phone.startswith("+") and phone[0].isdigit():
            phone = f"+{phone}"
        code = request.query_params.get("code", "").strip()
        simulate_outage = request.query_params.get("simulate_outage", "false").lower() == "true"

        user = get_object_or_404(User, phone=phone)

        if simulate_outage or not code:
            _, raw_otp = issue_otp_code(phone=phone, purpose="sudapass_fallback")
            Notification.objects.create(
                user=user,
                channel="sms",
                template="otp_fallback",
                payload={"text": f"رمزك {raw_otp}. صالح لمدة 10 دقائق."},
                status="sent",
            )
            record_audit_log(
                actor=user,
                action="SUDAPASS_OUTAGE_FALLBACK_OTP",
                target_type="User",
                target_id=str(user.id),
                details={"reason": "timeout_or_outage"},
                request=request,
            )
            resp_body = {
                "status": "fallback_otp",
                "message": "تعذر الاتصال بمنظومة سوداباس، تم التحول تلقائياً إلى مسار رمز التحقق عبر الرسائل القصيرة (OTP).",
                "phone": phone,
            }
            if getattr(settings, "ALLOW_DEV_OTP_PREVIEW", False):
                resp_body["dev_otp_preview"] = raw_otp
            return Response(resp_body, status=status.HTTP_200_OK)

        if not _verify_and_consume_sudapass_code(phone, code):
            record_audit_log(
                actor=user,
                action="SUDAPASS_INVALID_CODE_ATTEMPT",
                target_type="User",
                target_id=str(user.id),
                details={"phone": phone},
                request=request,
            )
            return Response(
                {
                    "code": "INVALID_SUDAPASS_CODE",
                    "message": "رمز تفويض سوداباس غير صالح أو منتهي الصلاحية.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        national_id = request.query_params.get("national_id", f"SDN-{ phone[-6:] }")
        user.is_verified = True
        user.verification_method = "sudapass"
        if not user.national_id_verified:
            user.national_id_verified = national_id
        user.save(update_fields=["is_verified", "verification_method", "national_id_verified"])

        record_audit_log(
            actor=user,
            action="VERIFY_IDENTITY_SUDAPASS",
            target_type="User",
            target_id=str(user.id),
            details={"verification_method": "sudapass", "national_id": user.national_id_verified},
            request=request,
        )
        return Response(generate_jwt_pair(user), status=status.HTTP_200_OK)


class TokenRefreshView(APIView):
    """POST /api/v1/auth/token/refresh — Rotate refresh token and issue new JWT pair."""

    permission_classes = [AllowAny]

    def post(self, request):
        allowed, retry_after = check_rate_limit(request, "auth_token_refresh", limit=30, window_seconds=300)
        if not allowed:
            return rate_limit_response(retry_after)
        refresh_token = request.data.get("refresh", "")
        payload = decode_jwt_token(refresh_token, expected_type="refresh")
        user = get_object_or_404(User, id=payload["sub"], is_active=True)
        token_fp = payload.get("pwd_fp")
        if not token_fp or not hmac.compare_digest(str(token_fp), _password_fingerprint(user)):
            return Response(
                {"code": "UNAUTHORIZED", "message": "انتهت صلاحية الجلسة بعد تغيير كلمة المرور. يرجى تسجيل الدخول مجدداً."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        # One-time rotation: the used refresh token is revoked immediately (replay protection)
        revoke_jwt_jti(payload.get("jti"))
        return Response(generate_jwt_pair(user), status=status.HTTP_200_OK)


class LogoutView(APIView):
    """POST /api/v1/auth/logout — Immediately revoke active access and optional refresh tokens."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if auth_header.startswith("Bearer "):
            access_token = auth_header[7:].strip()
            if access_token:
                try:
                    access_payload = decode_jwt_token(access_token, expected_type="access")
                    revoke_jwt_jti(access_payload.get("jti"))
                except Exception:
                    pass

        refresh_token = str(request.data.get("refresh", "")).strip()
        if refresh_token:
            try:
                refresh_payload = decode_jwt_token(refresh_token, expected_type="refresh")
                if str(refresh_payload.get("sub")) == str(request.user.id):
                    revoke_jwt_jti(refresh_payload.get("jti"))
            except Exception:
                pass

        cache.delete(f"nsp_auth_user_{request.user.id}")
        record_audit_log(
            actor=request.user,
            action="USER_LOGOUT",
            target_type="User",
            target_id=str(request.user.id),
            details={},
            request=request,
        )
        return Response(
            {"status": "ok", "message": "تم تسجيل الخروج وإلغاء صلاحية الجلسة بنجاح."},
            status=status.HTTP_200_OK,
        )


class AttestationView(APIView):
    """
    UC-18 & FR-06 / FR-09: POST /api/v1/attestations & GET /api/v1/attestations
    Allows a JobSeeker to request community/peer attestation for identity or informal skill,
    or an approved Attestor to view and grant attestations. Self-attestation is blocked.
    Enforces strict multi-tenant & role isolation:
    - Admin views all attestations.
    - Attestor views ONLY attestations assigned to them (`attestor=request.user`).
    - JobSeeker views ONLY their own attestations (`subject=request.user`).
    - Other roles (Employer, Trainer, Analyst) are forbidden (403).
    """

    permission_classes = [IsAuthenticated, RolePermission]
    allowed_roles = ["jobseeker", "attestor", "admin"]

    def get(self, request):
        if request.user.role == "admin":
            qs = Attestation.objects.select_related("attestor", "subject", "skill").order_by("-created_at")
        elif request.user.role == "attestor":
            qs = Attestation.objects.filter(attestor=request.user).select_related("attestor", "subject", "skill").order_by("-created_at")
        else:
            qs = Attestation.objects.filter(subject=request.user).select_related("attestor", "skill").order_by("-created_at")

        results = [
            {
                "id": str(a.id),
                "kind": a.kind,
                "attestor_phone": a.attestor.phone,
                "subject_phone": a.subject.phone,
                "skill_id": str(a.skill_id) if a.skill_id else None,
                "skill_name": a.skill.name_ar if a.skill else None,
                "skill_level": a.skill_level,
                "evidence_note": a.evidence_note,
                "status": a.status,
                "created_at": a.created_at.isoformat(),
            }
            for a in qs
        ]
        return Response({"results": results}, status=status.HTTP_200_OK)

    def post(self, request):
        data = request.data
        kind = data.get("kind", "skill")
        if kind not in ("identity", "skill"):
            return Response(
                {"code": "VALIDATION_ERROR", "message": "نوع التزكية يجب أن يكون identity أو skill."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if request.user.role == "attestor":
            attestor = request.user
            subject = get_object_or_404(User, id=data.get("subject_id"))
            initial_status = "approved"
        else:
            subject = request.user
            attestor_id = data.get("attestor_id")
            if attestor_id:
                attestor = get_object_or_404(User, id=attestor_id)
            else:
                attestor = User.objects.filter(role="attestor", is_active=True).first()
                if not attestor:
                    return Response(
                        {"code": "NOT_FOUND", "message": "لا يوجد مرشد مجتمعي معتمد متاح حالياً."},
                        status=status.HTTP_404_NOT_FOUND,
                    )
            initial_status = "pending"

        if attestor.id == subject.id:
            return Response(
                {"code": "VALIDATION_ERROR", "message": "لا يُسمح بالتزكية الذاتية (attestor != subject)."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        skill = None
        if kind == "skill":
            skill = get_object_or_404(Skill, id=data.get("skill_id"))

        attestation = Attestation.objects.create(
            attestor=attestor,
            subject=subject,
            kind=kind,
            skill=skill,
            skill_level=int(data.get("skill_level", 3)),
            evidence_note=data.get("evidence_note", "تزكية خبرة ميدانية موثقة"),
            status=initial_status,
        )

        if initial_status == "approved":
            _apply_approved_attestation(attestation)

        record_audit_log(
            actor=request.user,
            action="ATTESTATION_CREATED",
            target_type="Attestation",
            target_id=str(attestation.id),
            details={"kind": kind, "status": initial_status},
            request=request,
        )
        return Response(
            {
                "id": str(attestation.id),
                "kind": attestation.kind,
                "status": attestation.status,
                "message": "تم تسجيل التزكية بنجاح.",
            },
            status=status.HTTP_201_CREATED,
        )


def _apply_approved_attestation(attestation: Attestation):
    """Apply approved identity or informal skill attestation to subject profile."""
    subject = attestation.subject
    if attestation.kind == "identity":
        subject.is_verified = True
        subject.verification_method = "attestation"
        subject.save(update_fields=["is_verified", "verification_method"])
    elif attestation.kind == "skill" and attestation.skill_id:
        js = getattr(subject, "jobseeker_profile", None)
        if js:
            JobSeeker_Skill.objects.update_or_create(
                jobseeker=js,
                skill=attestation.skill,
                defaults={
                    "level": attestation.skill_level,
                    "source": "attested",
                    "verification_status": "attested",
                },
            )


class AttestationDecisionView(APIView):
    """PATCH /api/v1/attestations/{id}/decide — Approved Attestor (who owns the attestation) or Admin approves/rejects request."""

    permission_classes = [IsAuthenticated, RolePermission]
    allowed_roles = ["attestor", "admin"]

    def patch(self, request, pk):
        attestation = get_object_or_404(Attestation, id=pk)
        if request.user.role == "attestor" and attestation.attestor_id != request.user.id:
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "غير مصرح لك بالبت في طلب تزكية مسند إلى مرشد مجتمعي آخر (Object-Level RBAC).",
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        if attestation.status in ("approved", "rejected"):
            return Response(
                {
                    "code": "CONFLICT",
                    "message": f"تم البت في طلب التزكية مسبقاً بالحالة النهائية ({attestation.status}).",
                },
                status=status.HTTP_409_CONFLICT,
            )
        new_status = request.data.get("status")
        if new_status not in ("approved", "rejected"):
            return Response(
                {"code": "VALIDATION_ERROR", "message": "الحالة يجب أن تكون approved أو rejected."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        attestation.status = new_status
        attestation.save(update_fields=["status"])
        if new_status == "approved":
            _apply_approved_attestation(attestation)

        record_audit_log(
            actor=request.user,
            action=f"ATTESTATION_{new_status.upper()}",
            target_type="Attestation",
            target_id=str(attestation.id),
            details={"kind": attestation.kind, "subject_id": str(attestation.subject_id)},
            request=request,
        )
        return Response(
            {"id": str(attestation.id), "status": attestation.status},
            status=status.HTTP_200_OK,
        )


class MeConsentsView(APIView):
    """
    NFR-10: GET, PUT /api/v1/me/consents
    View, grant, or withdraw informed consent separately per purpose (matching, training, analytics).
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        consents = Consent.objects.filter(user=request.user).order_by("-granted_at")
        active_map = {}
        for c in consents:
            if c.purpose not in active_map:
                active_map[c.purpose] = {
                    "id": str(c.id),
                    "purpose": c.purpose,
                    "active": c.revoked_at is None,
                    "granted_at": c.granted_at.isoformat(),
                    "revoked_at": c.revoked_at.isoformat() if c.revoked_at else None,
                }
        return Response({"consents": list(active_map.values())}, status=status.HTTP_200_OK)

    def put(self, request):
        target_id = request.data.get("user_id") or request.query_params.get("user_id")
        if target_id and str(target_id) != str(request.user.id):
            return Response(
                {"code": "FORBIDDEN", "message": "غير مصرح لك بتعديل موافقات مستخدم آخر (Object-Level RBAC)."},
                status=status.HTTP_403_FORBIDDEN,
            )
        purpose = request.data.get("purpose")
        granted = bool(request.data.get("granted", True))
        if purpose not in ("matching", "training", "analytics"):
            return Response(
                {"code": "VALIDATION_ERROR", "message": "الغرض يجب أن يكون matching أو training أو analytics."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if granted:
            Consent.objects.filter(user=request.user, purpose=purpose, revoked_at__isnull=True).update(
                revoked_at=timezone.now()
            )
            c = Consent.objects.create(user=request.user, purpose=purpose)
            action_name = "CONSENT_GRANTED"
        else:
            Consent.objects.filter(user=request.user, purpose=purpose, revoked_at__isnull=True).update(
                revoked_at=timezone.now()
            )
            c = Consent.objects.filter(user=request.user, purpose=purpose).order_by("-granted_at").first()
            action_name = "CONSENT_REVOKED"

        record_audit_log(
            actor=request.user,
            action=action_name,
            target_type="Consent",
            target_id=str(c.id) if c else purpose,
            details={"purpose": purpose, "granted": granted},
            request=request,
        )
        cache.delete_many([f"nsp_auth_user_{request.user.id}", f"nsp_consents_{request.user.id}"])
        return Response(
            {"purpose": purpose, "active": granted, "message": "تم تحديث إعدادات الموافقة بنجاح."},
            status=status.HTTP_200_OK,
        )


class MeProfileView(APIView):
    """
    GET, PATCH /api/v1/me/profile
    View and rectify user & JobSeeker profile (Right to Rectification - §5.8.6).
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        payload = {
            "id": str(user.id),
            "phone": user.phone,
            "email": user.email,
            "role": user.role,
            "region": user.region,
            "is_verified": user.is_verified,
            "verification_method": user.verification_method,
        }
        if hasattr(user, "jobseeker_profile"):
            js = user.jobseeker_profile
            payload["university"] = js.university
            payload["specialization"] = js.specialization
            payload["jobseeker"] = {
                "id": str(js.id),
                "full_name": js.full_name,
                "birth_year": js.birth_year,
                "education_level": js.education_level,
                "years_experience": js.years_experience,
                "is_displaced": js.is_displaced_bool,
                "electricity_access": js.electricity_access,
                "internet_access": js.internet_access,
                "languages": js.languages,
                "bio": js.bio,
                "university": js.university,
                "specialization": js.specialization,
            }
        elif hasattr(user, "employer_profile"):
            emp = user.employer_profile
            payload["employer"] = {
                "id": str(emp.id),
                "org_name": emp.org_name,
                "sector": emp.sector,
                "region": emp.region,
                "size_band": emp.size_band,
                "is_approved": emp.is_approved,
            }
        elif hasattr(user, "training_center_profile"):
            tc = user.training_center_profile
            payload["training_center"] = {
                "id": str(tc.id),
                "name": tc.name,
                "region": tc.region,
                "accreditation_no": tc.accreditation_no,
                "is_approved": tc.is_approved,
            }
        return Response(payload, status=status.HTTP_200_OK)

    def patch(self, request):
        user = request.user
        data = request.data
        # Object-Level RBAC / IDOR protection: block attempts to specify another user's ID or phone
        target_id = (
            data.get("user_id")
            or data.get("id")
            or data.get("jobseeker_id")
            or data.get("employer_id")
            or data.get("center_id")
            or request.query_params.get("user_id")
        )
        if target_id and str(target_id) not in (
            str(user.id),
            str(getattr(getattr(user, "jobseeker_profile", None), "id", "")),
            str(getattr(getattr(user, "employer_profile", None), "id", "")),
            str(getattr(getattr(user, "training_center_profile", None), "id", "")),
        ):
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "غير مصرح لك بالتعديل على بيانات مستخدم آخر (Object-Level RBAC).",
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        if "phone" in data and str(data["phone"]).strip() != user.phone:
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "غير مصرح بتغيير رقم الهاتف الأساسي أو انتحال رقم مستخدم آخر.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        # OWASP API3:2023 BOPLA / Mass-Assignment protection: reject privileged property modifications
        forbidden_bopla_fields = {
            "role",
            "is_verified",
            "is_approved",
            "is_staff",
            "is_superuser",
            "password",
            "password_hash",
            "national_id_verified",
        }
        if any(f in data for f in forbidden_bopla_fields):
            return Response(
                {
                    "code": "FORBIDDEN",
                    "message": "غير مصرح بتعديل الحقول السيادية أو صلاحيات الاعتماد عبر واجهة الملف الشخصي (BOPLA Protection).",
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        if "region" in data:
            user.region = data["region"]
        if "email" in data:
            user.email = data["email"] or None
        user.save()

        if hasattr(user, "jobseeker_profile"):
            js = user.jobseeker_profile
            if "specialization" in data:
                new_spec = str(data.get("specialization") or "").strip()
                if not is_valid_specialization(new_spec):
                    return Response(
                        {"code": "VALIDATION_ERROR", "message": "التخصص المحدد غير صالح."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                js.specialization = new_spec
            if "university" in data:
                js.university = str(data.get("university") or "").strip()[:160]
            for field in (
                "full_name",
                "birth_year",
                "education_level",
                "years_experience",
                "electricity_access",
                "internet_access",
                "languages",
                "bio",
            ):
                if field in data:
                    setattr(js, field, data[field])
            if "is_displaced" in data:
                js.is_displaced = str(data["is_displaced"]).lower()
            js.save()

        record_audit_log(
            actor=user,
            action="PROFILE_RECTIFIED",
            target_type="User",
            target_id=str(user.id),
            details={"updated_fields": list(data.keys())},
            request=request,
        )
        cache.delete_many([
            f"nsp_auth_user_{user.id}",
            f"nsp_login_user_{user.phone}",
            f"nsp_user_fullname_{user.id}",
            f"nsp_me_job_recs_{user.id}",
            f"nsp_me_gap_{user.id}_first_",
            f"nsp_me_train_recs_{user.id}_first",
        ])
        return self.get(request)

    def put(self, request):
        return self.patch(request)


class MeAccountDeleteView(APIView):
    """
    NFR-10 & §5.8.6: DELETE /api/v1/me/account
    Right to Erasure: Immediately deactivates the account (`is_active = false`),
    anonymizes PII fields while retaining non-identifiable aggregated statistics,
    and logs the action in Audit_Log.
    """

    permission_classes = [IsAuthenticated]

    def delete(self, request):
        user = request.user
        target_id = request.data.get("user_id") or request.query_params.get("user_id")
        if target_id and str(target_id) != str(user.id):
            return Response(
                {"code": "FORBIDDEN", "message": "غير مصرح لك بحذف حساب مستخدم آخر (Object-Level RBAC)."},
                status=status.HTTP_403_FORBIDDEN,
            )
        user.is_active = False
        user.deletion_requested_at = timezone.now()
        user.phone = f"deleted-{str(user.id)[:8]}"
        user.email = None
        user.national_id_verified = None
        user.save()

        if hasattr(user, "jobseeker_profile"):
            js = user.jobseeker_profile
            js.full_name = "مستخدم مجهّل (تم حذف الحساب)"
            js.birth_year = ""
            js.bio = ""
            js.save()

        Consent.objects.filter(user=user, revoked_at__isnull=True).update(
            revoked_at=timezone.now()
        )

        record_audit_log(
            actor=None,
            action="ACCOUNT_ERASURE_ANONYMIZED",
            target_type="User",
            target_id=str(user.id),
            details={"scheduled_within_days": 30},
            request=request,
        )
        cache.delete_many([
            f"nsp_auth_user_{user.id}",
            f"nsp_user_fullname_{user.id}",
        ])
        return Response(
            {
                "status": "deactivated_and_anonymized",
                "message": "تم تعطيل الحساب فوراً وتجهيل البيانات الشخصية وفق سياسة الخصوصية وحق الحذف.",
            },
            status=status.HTTP_200_OK,
        )


class AdminUserApprovalView(APIView):
    """
    UC-19 & Table 5.13: PATCH /api/v1/admin/users/{id}/approval
    Admin approves Employer, TrainingCenter, or Attestor accounts.
    """

    permission_classes = [IsAuthenticated, RolePermission]
    allowed_roles = ["admin"]

    def patch(self, request, pk):
        target_user = get_object_or_404(User, id=pk)
        is_approved = bool(request.data.get("is_approved", True))
        target_user.is_verified = is_approved
        target_user.save(update_fields=["is_verified"])

        if hasattr(target_user, "employer_profile"):
            emp = target_user.employer_profile
            emp.is_approved = is_approved
            emp.save(update_fields=["is_approved"])
        if hasattr(target_user, "training_center_profile"):
            tc = target_user.training_center_profile
            tc.is_approved = is_approved
            tc.save(update_fields=["is_approved"])

        record_audit_log(
            actor=request.user,
            action="ADMIN_USER_APPROVAL",
            target_type="User",
            target_id=str(target_user.id),
            details={"role": target_user.role, "is_approved": is_approved},
            request=request,
        )
        cache.delete_many([
            f"nsp_auth_user_{target_user.id}",
            f"nsp_login_user_{target_user.phone}",
            f"nsp_user_fullname_{target_user.id}",
        ])
        return Response(
            {
                "user_id": str(target_user.id),
                "role": target_user.role,
                "is_approved": is_approved,
            },
            status=status.HTTP_200_OK,
        )
