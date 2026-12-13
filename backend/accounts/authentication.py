"""
JWT Authentication, Token Rotation (15-min Access Token, 7-day Refresh Token),
and Object-Level RBAC Permissions Matrix (§5.11.1 - Table 5.17).
"""
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets
import jwt
from django.conf import settings
from django.core.cache import cache
from rest_framework import exceptions, permissions
from rest_framework.authentication import BaseAuthentication
from accounts.models import User
from analytics.models import Audit_Log

# In-memory / cache-backed revoked JTI store for one-time refresh token rotation and explicit token revocation
_REVOKED_JTIS: set[str] = set()


def _password_fingerprint(user: User) -> str:
    """Compute a non-reversible 16-hex-char fingerprint of the current password hash to invalidate tokens on password change."""
    return hashlib.sha256(f"{user.id}:{user.password}".encode("utf-8")).hexdigest()[:16]


def revoke_jwt_jti(jti: str) -> None:
    if jti:
        _REVOKED_JTIS.add(str(jti))
        cache.set(f"nsp_revoked_jti_{jti}", True, timeout=7 * 86400)


def is_jwt_jti_revoked(jti: str | None) -> bool:
    if not jti:
        return False
    return str(jti) in _REVOKED_JTIS or bool(cache.get(f"nsp_revoked_jti_{jti}"))


def generate_jwt_pair(user: User) -> dict:
    """Issue short-lived JWT access token (15 min) and refresh token (7 days) per NFR-03."""
    now = datetime.now(timezone.utc)
    access_exp = now + timedelta(minutes=getattr(settings, "JWT_ACCESS_TTL_MINUTES", 15))
    refresh_exp = now + timedelta(days=getattr(settings, "JWT_REFRESH_TTL_DAYS", 7))

    pwd_fp = _password_fingerprint(user)
    access_payload = {
        "sub": str(user.id),
        "jti": secrets.token_hex(12),
        "pwd_fp": pwd_fp,
        "phone": user.phone,
        "role": user.role,
        "is_verified": user.is_verified,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int(access_exp.timestamp()),
    }
    refresh_payload = {
        "sub": str(user.id),
        "jti": secrets.token_hex(12),
        "pwd_fp": pwd_fp,
        "role": user.role,
        "type": "refresh",
        "iat": int(now.timestamp()),
        "exp": int(refresh_exp.timestamp()),
    }
    access_token = jwt.encode(access_payload, settings.SECRET_KEY, algorithm="HS256")
    refresh_token = jwt.encode(refresh_payload, settings.SECRET_KEY, algorithm="HS256")
    fn_cache_key = f"nsp_user_fullname_{user.id}"
    full_name = cache.get(fn_cache_key)
    if not full_name:
        full_name = user.phone
        if user.role == "jobseeker" and hasattr(user, "jobseeker_profile"):
            full_name = user.jobseeker_profile.full_name
        elif user.role == "employer" and hasattr(user, "employer_profile"):
            full_name = user.employer_profile.org_name
        elif user.role == "trainer" and hasattr(user, "training_center_profile"):
            full_name = user.training_center_profile.name
        else:
            role_titles = {
                "admin": "مدير النظام الوطني",
                "analyst": "المحلل الحكومي",
                "attestor": "المرشد المجتمعي المعتمد",
            }
            full_name = role_titles.get(user.role, user.phone)
        cache.set(fn_cache_key, full_name, timeout=60)

    user_payload = {
        "id": str(user.id),
        "phone": user.phone,
        "full_name": full_name,
        "role": user.role,
        "is_verified": user.is_verified,
        "verification_method": user.verification_method,
        "region": user.region,
    }
    if user.role == "jobseeker" and hasattr(user, "jobseeker_profile"):
        user_payload["university"] = user.jobseeker_profile.university
        user_payload["specialization"] = user.jobseeker_profile.specialization

    return {
        "access": access_token,
        "refresh": refresh_token,
        "expires_in": getattr(settings, "JWT_ACCESS_TTL_MINUTES", 15) * 60,
        "user": user_payload,
    }


def decode_jwt_token(token: str, expected_type: str = "access") -> dict:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
    except jwt.ExpiredSignatureError as exc:
        raise exceptions.AuthenticationFailed("انتهت صلاحية رمز المصادقة (JWT).") from exc
    except jwt.InvalidTokenError as exc:
        raise exceptions.AuthenticationFailed("رمز المصادقة غير صالح.") from exc

    if payload.get("type") != expected_type:
        raise exceptions.AuthenticationFailed("نوع رمز المصادقة غير مطابق.")
    if is_jwt_jti_revoked(payload.get("jti")):
        raise exceptions.AuthenticationFailed("تم إبطال رمز المصادقة مسبقاً (Token Revoked).")
    return payload


class JWTAuthentication(BaseAuthentication):
    """Bearer JWT Authentication for /api/v1/ endpoints."""

    keyword = "Bearer"

    def authenticate_header(self, request):
        return self.keyword

    def authenticate(self, request):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header or not auth_header.startswith(f"{self.keyword} "):
            return None
        token = auth_header[len(self.keyword) + 1 :].strip()
        payload = decode_jwt_token(token, expected_type="access")
        cache_key = f"nsp_auth_user_{payload['sub']}"
        user = cache.get(cache_key)
        if user is None:
            try:
                user = User.objects.select_related(
                    "jobseeker_profile", "employer_profile", "training_center_profile"
                ).get(id=payload["sub"], is_active=True)
                cache.set(cache_key, user, timeout=60)
            except User.DoesNotExist as exc:
                raise exceptions.AuthenticationFailed("الحساب غير موجود أو معطّل.") from exc
        elif not user.is_active:
            raise exceptions.AuthenticationFailed("الحساب غير موجود أو معطّل.")
        # Strictly invalidate tokens issued prior to a password change/reset (require matching pwd_fp)
        token_pwd_fp = payload.get("pwd_fp")
        if not token_pwd_fp or not hmac.compare_digest(str(token_pwd_fp), _password_fingerprint(user)):
            raise exceptions.AuthenticationFailed("انتهت صلاحية الجلسة بعد تغيير كلمة المرور. يرجى تسجيل الدخول مجدداً.")
        return (user, payload)


def record_audit_log(
    actor: User | None,
    action: str,
    target_type: str,
    target_id: str = "",
    details: dict | None = None,
    request=None,
) -> Audit_Log:
    """Append an immutable entry to Audit_Log (§5.8.4 & §5.11.2)."""
    ip_addr = None
    if request is not None:
        xff = request.META.get("HTTP_X_FORWARDED_FOR")
        ip_addr = xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR")
    return Audit_Log.objects.create(
        actor=actor if (actor and getattr(actor, "is_authenticated", False)) else None,
        action=action,
        target_type=target_type,
        target_id=str(target_id),
        ip_address=ip_addr,
        details=details or {},
    )


class RolePermission(permissions.BasePermission):
    """Role-Based Access Control (RBAC) enforcing allowed_roles on views."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        allowed_roles = getattr(view, "allowed_roles", None)
        if not allowed_roles:
            return True
        return request.user.role in allowed_roles


class IsOwnerOrAdminPermission(permissions.BasePermission):
    """Object-Level RBAC preventing IDOR attacks (§5.8.1 item 4 & §5.11.2 STRIDE)."""

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.role == "admin":
            return True
        if hasattr(obj, "user_id") and str(obj.user_id) == str(request.user.id):
            return True
        if hasattr(obj, "jobseeker") and str(obj.jobseeker.user_id) == str(request.user.id):
            return True
        if hasattr(obj, "employer") and str(obj.employer.user_id) == str(request.user.id):
            return True
        return False
