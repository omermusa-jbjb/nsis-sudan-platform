"""
Cloudflare-Grade WAF, SQLi/XSS Sanitization, Sensitive Field Scrubber,
and Sub-200ms Latency Tracking Middleware (`core/middleware.py`).
"""
import json
import re
import time
from urllib.parse import unquote
from django.http import JsonResponse

SQLI_PATTERNS = [
    re.compile(r"'\s*OR\s+'?1'?\s*=\s*'?1", re.IGNORECASE),
    re.compile(r'"\s*OR\s+"?1"?\s*=\s*"?1', re.IGNORECASE),
    re.compile(r"\bUNION\s+(ALL\s+)?SELECT\b", re.IGNORECASE),
    re.compile(r";\s*(DROP|DELETE|UPDATE|INSERT|ALTER)\s+", re.IGNORECASE),
    re.compile(r"\bDROP\s+TABLE\b", re.IGNORECASE),
    re.compile(r"--\s*$", re.IGNORECASE),
    re.compile(r"\bSLEEP\s*\(\s*\d+\s*\)", re.IGNORECASE),
    re.compile(r"\bBENCHMARK\s*\(", re.IGNORECASE),
]

XSS_PATTERNS = [
    re.compile(r"<\s*script\b", re.IGNORECASE),
    re.compile(r"javascript\s*:", re.IGNORECASE),
    re.compile(r"data\s*:\s*text/html", re.IGNORECASE),
    re.compile(r"\bon(error|load|mouseover|click|focus|blur|mouse\w*|pointer\w*|animation\w*)\s*=", re.IGNORECASE),
    re.compile(r"<\s*(iframe|object|embed)\b", re.IGNORECASE),
    re.compile(r"<\s*svg\b[^>]*\bonload\b", re.IGNORECASE),
    re.compile(r"<\s*img\b[^>]*\bonerror\b", re.IGNORECASE),
]

INJECTION_PATTERNS = [
    re.compile(r"(?:;|\|\||&&)\s*(?:cat|ls|id|whoami|uname|wget|curl|sh|bash|powershell|cmd\.exe)\b", re.IGNORECASE),
    re.compile(r"\$\([^)]{1,120}\)"),
    re.compile(r"\{\{\s*[^}]{0,80}(?:__class__|__mro__|__subclasses__|config|self|7\s*\*\s*7)[^}]{0,80}\}\}"),
    re.compile(r"\{%\s*(?:import|include|extends|eval)[^%]{0,80}%\}", re.IGNORECASE),
    re.compile(r"(?:%0d%0a|\r\n)\s*(?:Set-Cookie|Location|Content-Type|X-Forwarded-For)\s*:", re.IGNORECASE),
    re.compile(r"(?:\.\./|\.\.\\|%2e%2e%2f|%2e%2e/)", re.IGNORECASE),
]

FORBIDDEN_RESPONSE_KEYS = {
    "password",
    "password_hash",
    "secret_key",
    "field_encryption_key",
    "private_key",
    "code_hash",
    "jwt_secret",
}


def inspect_value_for_attacks(val) -> str | None:
    """Recursively inspect strings, lists, and dicts for SQLi, XSS, SSTI, Command, or CRLF/Traversal payloads."""
    if isinstance(val, str):
        for pat in SQLI_PATTERNS:
            if pat.search(val):
                return "WAF_SQLI_BLOCKED"
        for pat in XSS_PATTERNS:
            if pat.search(val):
                return "WAF_XSS_BLOCKED"
        for pat in INJECTION_PATTERNS:
            if pat.search(val):
                return "WAF_INJECTION_BLOCKED"
    elif isinstance(val, dict):
        for k, v in val.items():
            # Skip base64 image payloads for generic pattern scan, still scan keys
            if k == "image_base64" and isinstance(v, str) and v.startswith("data:image/"):
                res = inspect_value_for_attacks(k)
            else:
                res = inspect_value_for_attacks(k) or inspect_value_for_attacks(v)
            if res:
                return res
    elif isinstance(val, list):
        for item in val:
            res = inspect_value_for_attacks(item)
            if res:
                return res
    return None


def scrub_sensitive_keys(data):
    """Ensure sensitive keys (password_hash, secret_key, etc.) never leak in JSON responses."""
    if isinstance(data, dict):
        return {
            k: scrub_sensitive_keys(v)
            for k, v in data.items()
            if str(k).lower() not in FORBIDDEN_RESPONSE_KEYS
        }
    if isinstance(data, list):
        return [scrub_sensitive_keys(item) for item in data]
    return data


class SecurityWAFAndLatencyMiddleware:
    """
    1. Measures API latency (`X-Response-Time-Ms`).
    2. Blocks SQL Injection and Cross-Site Scripting (XSS) in query params and JSON body.
    3. Scrubs any sensitive keys from outgoing JSON responses.
    4. Attaches strict OWASP security headers.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        t0 = time.perf_counter()

        # 1. Inspect path, raw query string, and GET params for SQLi / XSS / Traversal / Injection
        raw_path = request.META.get("RAW_URI") or request.path_info or ""
        decoded_path = unquote(raw_path)
        path_attack = inspect_value_for_attacks(raw_path) or inspect_value_for_attacks(decoded_path)
        if path_attack:
            return self._block_response(path_attack, "Request path contains forbidden pattern.", t0)

        raw_qs = request.META.get("QUERY_STRING", "")
        if raw_qs:
            qs_attack = inspect_value_for_attacks(raw_qs) or inspect_value_for_attacks(unquote(raw_qs))
            if qs_attack:
                return self._block_response(qs_attack, "Query string contains forbidden pattern.", t0)

        for k, v in request.GET.items():
            attack = inspect_value_for_attacks(k) or inspect_value_for_attacks(v)
            if attack:
                return self._block_response(attack, f"Query parameter '{k}' contains forbidden pattern.", t0)

        # 2. Inspect Form-Encoded (POST) and JSON Request Body for SQLi / XSS / Injection
        if request.method in ("POST", "PUT", "PATCH"):
            ctype = request.content_type or ""
            if "application/json" in ctype:
                try:
                    raw_body = request.body.decode("utf-8", errors="ignore")
                    if raw_body:
                        parsed = json.loads(raw_body)
                        attack = inspect_value_for_attacks(parsed)
                        if attack:
                            return self._block_response(attack, "Request body contains malicious payload.", t0)
                except Exception:
                    pass
            elif request.POST:
                for k, v in request.POST.items():
                    attack = inspect_value_for_attacks(k) or inspect_value_for_attacks(v)
                    if attack:
                        return self._block_response(attack, f"Form field '{k}' contains forbidden pattern.", t0)

        response = self.get_response(request)

        # 3. Scrub outgoing JSON responses to prevent Sensitive Data Exposure
        if hasattr(response, "data") and isinstance(response.data, (dict, list)):
            response.data = scrub_sensitive_keys(response.data)
            if getattr(response, "_is_rendered", False):
                response._is_rendered = False
                response.render()

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        response["X-Response-Time-Ms"] = str(elapsed_ms)
        self._apply_security_headers(response)
        return response

    @staticmethod
    def _apply_security_headers(response):
        response["X-Content-Type-Options"] = "nosniff"
        response["X-Frame-Options"] = "DENY"
        response["X-XSS-Protection"] = "1; mode=block"
        response["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response["Cross-Origin-Opener-Policy"] = "same-origin"
        response["Permissions-Policy"] = "camera=(self), microphone=(), geolocation=(), payment=()"
        response["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: blob:; "
            "font-src 'self' data:; "
            "connect-src 'self' http://127.0.0.1:8000 http://localhost:8000 http://127.0.0.1:8001 http://localhost:8001; "
            "frame-ancestors 'none'; "
            "base-uri 'self'; "
            "form-action 'self'"
        )

    @staticmethod
    def _block_response(code: str, detail: str, t0: float) -> JsonResponse:
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        resp = JsonResponse(
            {
                "code": code,
                "message": "تم حظر الطلب بواسطة جدار الحماية السيادي لمنصة ذكاء المهارات الوطنية (SQLi / XSS Protection).",
                "details": detail,
            },
            status=400,
        )
        resp["X-Response-Time-Ms"] = str(elapsed_ms)
        SecurityWAFAndLatencyMiddleware._apply_security_headers(resp)
        return resp
