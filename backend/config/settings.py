"""
Django 5.x Settings for National Skills Intelligence Platform (Modular Monolith)
Covers: 8 Domain Apps, Argon2 Hashing, JWT Short-lived Tokens, AES-256 Encryption Key,
and Operational Constants (SYNC_MAX_AGE = 30 days, CLOCK_SKEW_TOLERANCE = 5 min, GAP_ALERT_THRESHOLD = 0.25).
"""
import os
from datetime import timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "nsp-mvp-secret-key-sudan-skills-platform-2026-secure",
)
FIELD_ENCRYPTION_KEY = os.environ.get(
    "FIELD_ENCRYPTION_KEY",
    "aes256-gcm-master-key-sudan-national-skills-2026",
)

DEBUG = os.environ.get("DJANGO_DEBUG", "False").lower() in ("true", "1", "yes")

# Production guard: refuse to boot with the bundled development secrets when a production DB is configured
if os.environ.get("POSTGRES_DB") and not DEBUG:
    if "DJANGO_SECRET_KEY" not in os.environ or "FIELD_ENCRYPTION_KEY" not in os.environ:
        raise RuntimeError("DJANGO_SECRET_KEY and FIELD_ENCRYPTION_KEY must be set in production.")
ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,testserver,skills.gov.sd").split(",")
    if h.strip()
]
RENDER_EXTERNAL_HOSTNAME = os.environ.get("RENDER_EXTERNAL_HOSTNAME", "").strip()
CSRF_TRUSTED_ORIGINS = []
if RENDER_EXTERNAL_HOSTNAME:
    if RENDER_EXTERNAL_HOSTNAME not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
    CSRF_TRUSTED_ORIGINS.append(f"https://{RENDER_EXTERNAL_HOSTNAME}")
if os.environ.get("RENDER"):
    if ".onrender.com" not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(".onrender.com")
    if "https://*.onrender.com" not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append("https://*.onrender.com")

SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_BROWSER_XSS_FILTER = True
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"

HTTPS_ENABLED = os.environ.get("HTTPS_ENABLED", "False").lower() in ("true", "1", "yes")
if HTTPS_ENABLED:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

TELECOM_WEBHOOK_SECRET = os.environ.get("TELECOM_WEBHOOK_SECRET", SECRET_KEY)
# Never expose dev_otp_preview in production PostgreSQL deployments; allow in local SQLite dev/test simulator
ALLOW_DEV_OTP_PREVIEW = os.environ.get(
    "ALLOW_DEV_OTP_PREVIEW",
    "False" if os.environ.get("POSTGRES_DB") else "True",
).lower() in ("true", "1", "yes")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third-party
    "rest_framework",
    "corsheaders",
    # Modular Monolith 8 Domain Apps (§5.3.3)
    "core",
    "accounts",
    "assessments",
    "matching",
    "jobs",
    "training",
    "analytics",
    "sync",
    "gateway",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "core.middleware.SecurityWAFAndLatencyMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Database Configuration: PostgreSQL 16 in production/Docker, SQLite locally for immediate runs
if os.environ.get("POSTGRES_DB"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("POSTGRES_DB", "national_skills_db"),
            "USER": os.environ.get("POSTGRES_USER", "nsp_user"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "nsp_pass"),
            "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
            "CONN_MAX_AGE": 60,
            "OPTIONS": {
                "timeout": 30,
                "transaction_mode": "IMMEDIATE",
                "init_command": "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA busy_timeout=30000;",
            },
        }
    }

# Redis Cache Configuration with automatic LocMemCache fallback for local non-Docker runs
REDIS_URL = os.environ.get("REDIS_URL", "")
if REDIS_URL:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.redis.RedisCache",
            "LOCATION": REDIS_URL,
            "TIMEOUT": 120,
        }
    }
else:
    CACHES = {
        "default": {
            "BACKEND": "core.cache.FastInMemoryCache",
            "LOCATION": "nsp-sudan-local-redis-fallback",
            "TIMEOUT": 120,
        }
    }

AUTH_USER_MODEL = "accounts.User"

# Argon2 first as mandated by NFR-03 & Table 5.1 / Table 5.9
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]

LANGUAGE_CODE = "ar"
TIME_ZONE = "Africa/Khartoum"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = [
    o.strip()
    for o in os.environ.get(
        "CORS_ALLOWED_ORIGINS",
        "http://127.0.0.1:8000,http://localhost:8000,http://127.0.0.1:8100,https://skills.gov.sd",
    ).split(",")
    if o.strip()
]
if RENDER_EXTERNAL_HOSTNAME:
    _render_origin = f"https://{RENDER_EXTERNAL_HOSTNAME}"
    if _render_origin not in CORS_ALLOWED_ORIGINS:
        CORS_ALLOWED_ORIGINS.append(_render_origin)
CORS_ALLOW_CREDENTIALS = False
CORS_ALLOW_METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
CORS_ALLOW_HEADERS = [
    "authorization",
    "content-type",
    "accept",
    "x-requested-with",
    "x-aggregator-signature",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "accounts.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "EXCEPTION_HANDLER": "core.exceptions.unified_exception_handler",
}

# Engineering & Algorithmic Constants (§5.8.1, §5.10.2, §5.10.4)
JWT_ACCESS_TTL_MINUTES = 15
JWT_REFRESH_TTL_DAYS = 7
SYNC_MAX_AGE_DAYS = 30
CLOCK_SKEW_TOLERANCE_SECONDS = 300  # 5 minutes
GAP_ALERT_THRESHOLD = 0.25          # 25% skill gap alert threshold
CONFIDENCE_THRESHOLD = 0.85         # Calibrated confidence threshold for QR CV & high confidence
FAIRNESS_DIR_THRESHOLD = 0.80       # Four-Fifths Rule (EEOC, 1978)
FAIRNESS_EOD_THRESHOLD = 0.10       # Equal Opportunity Difference (Hardt et al., 2016)
FAIRNESS_MIN_GROUP_SIZE = 30        # N < 30 triggers 'human_review'
STATISTICAL_CELL_SUPPRESSION = 10   # Suppress cells with < 10 individuals (NFR-10)
AI_SERVICE_URL = os.environ.get("AI_SERVICE_URL", "http://127.0.0.1:8001").strip()
