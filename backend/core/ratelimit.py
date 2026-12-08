import threading
import time
from rest_framework import status
from rest_framework.response import Response

_RATE_LIMIT_LOCK = threading.Lock()
_RATE_LIMIT_BUCKETS: dict[str, list[float]] = {}


def get_client_ip(request) -> str:
    """Extract client IP address from X-Forwarded-For or REMOTE_ADDR."""
    xff = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if xff:
        first_ip = xff.split(",")[0].strip()
        if first_ip:
            return first_ip
    return request.META.get("REMOTE_ADDR", "127.0.0.1") or "127.0.0.1"


def check_rate_limit(
    request,
    scope: str,
    limit: int,
    window_seconds: int,
    key_suffix: str = "",
) -> tuple[bool, int]:
    """
    Thread-safe sliding-window rate limiter isolated from django.core.cache.clear().
    Returns (allowed: bool, retry_after_seconds: int).
    """
    ip = get_client_ip(request)
    bucket_key = f"{scope}:{ip}:{key_suffix}" if key_suffix else f"{scope}:{ip}"
    now = time.monotonic()
    cutoff = now - window_seconds

    with _RATE_LIMIT_LOCK:
        timestamps = [ts for ts in _RATE_LIMIT_BUCKETS.get(bucket_key, []) if ts > cutoff]
        if len(timestamps) >= limit:
            _RATE_LIMIT_BUCKETS[bucket_key] = timestamps
            retry_after = max(1, int(window_seconds - (now - timestamps[0])))
            return False, retry_after
        timestamps.append(now)
        _RATE_LIMIT_BUCKETS[bucket_key] = timestamps
        return True, 0


def rate_limit_response(
    retry_after: int,
    message: str = "تم تجاوز الحد المسموح به للطلبات. يرجى المحاولة لاحقاً.",
) -> Response:
    """Return standardized HTTP 429 response with Retry-After header."""
    return Response(
        {
            "code": "RATE_LIMITED",
            "message": message,
            "retry_after_seconds": retry_after,
        },
        status=status.HTTP_429_TOO_MANY_REQUESTS,
        headers={"Retry-After": str(retry_after)},
    )


def reset_rate_limits() -> None:
    """Clear all rate-limit buckets (used for deterministic pytest isolation)."""
    with _RATE_LIMIT_LOCK:
        _RATE_LIMIT_BUCKETS.clear()
