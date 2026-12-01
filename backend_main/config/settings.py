import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parent

# Load BASE_DIR/.env first, with PROJECT_ROOT/.env as fallback.
# override=False ensures actual server environment variables take precedence.
if (BASE_DIR / ".env").is_file():
    load_dotenv(BASE_DIR / ".env", override=False)
if (PROJECT_ROOT / ".env").is_file():
    load_dotenv(PROJECT_ROOT / ".env", override=False)

# Security
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "").strip()

if not SECRET_KEY:
    raise ValueError("DJANGO_SECRET_KEY is missing from the environment or .env file")

DEBUG = os.getenv("DJANGO_DEBUG", "False").lower() in ("true", "1", "yes")

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv(
        "DJANGO_ALLOWED_HOSTS",
        "127.0.0.1,localhost",
    ).split(",")
    if host.strip()
]

# Automatically allow Render host when deployed on Render
if os.getenv("RENDER") == "true" or os.getenv("RENDER_EXTERNAL_HOSTNAME"):
    for host in ["rovex-1f34.onrender.com", ".onrender.com"]:
        if host not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(host)
    _render_host = os.getenv("RENDER_EXTERNAL_HOSTNAME")
    if _render_host and _render_host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(_render_host)

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CSRF_TRUSTED_ORIGINS",
        "http://localhost:5173,https://rovex-1f34.onrender.com",
    ).split(",")
    if origin.strip()
]

# Applications
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",
    "rest_framework",
    "rest_framework.authtoken",
    "api",
]

# Middleware
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:5173",
    ).split(",")
    if origin.strip()
]

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173").rstrip("/")
EMAIL_VERIFICATION_REQUIRED = os.getenv("EMAIL_VERIFICATION_REQUIRED", "True").lower() == "true"


ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Database: Supabase PostgreSQL
# We will test the connection before running migrations.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("DB_NAME", "postgres"),
        "USER": os.getenv("DB_USER", ""),
        "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "HOST": os.getenv("DB_HOST", ""),
        "PORT": os.getenv("DB_PORT", "5432"),
        "CONN_MAX_AGE": 60,
        "OPTIONS": {
            "sslmode": "require",
        },
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = "static/"

# Media files
MEDIA_URL = os.getenv("MEDIA_URL", "/media/")
MEDIA_ROOT = Path(os.getenv("MEDIA_ROOT", PROJECT_ROOT.parent / "rovex_media")).resolve()

# Cache Configuration
REDIS_URL = os.getenv("REDIS_URL", "").strip()
if REDIS_URL:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.redis.RedisCache",
            "LOCATION": REDIS_URL,
        }
    }
else:
    print(
        "WARNING: REDIS_URL is not configured. Falling back to default local-memory cache. "
        "For multi-worker deployments without Redis, throttle counters will not be shared. "
        "Gunicorn should run with: -w 1 --threads 8",
        flush=True,
    )
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "rovex-default-cache",
        }
    }

# Authentication
AUTH_USER_MODEL = "api.User"

# Email
if DEBUG:
    EMAIL_BACKEND = os.getenv(
        "EMAIL_BACKEND",
        "django.core.mail.backends.console.EmailBackend",
    )
else:
    EMAIL_BACKEND = os.getenv(
        "EMAIL_BACKEND",
        "django.core.mail.backends.smtp.EmailBackend",
    )

EMAIL_HOST = os.getenv("EMAIL_HOST", "localhost")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "True").lower() in ("true", "1", "yes")
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "webmaster@localhost")

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.ScopedRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "30/minute",
        "login": "20/minute",
        "register": "5/minute",
        "password_reset_request": "5/minute",
        "password_reset_confirm": "5/minute",
        "resend_verification": "5/minute",
    },
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
}

# Production Security Settings & Startup Validation (active only when DEBUG is False)
def _bool_env(var_name: str, default: bool) -> bool:
    val = os.getenv(var_name)
    if val is None:
        return default
    return val.strip().lower() in ("true", "1", "yes")

if not DEBUG:
    proxy_header = os.getenv("SECURE_PROXY_SSL_HEADER", "HTTP_X_FORWARDED_PROTO,https").strip()
    if proxy_header:
        parts = [p.strip() for p in proxy_header.split(",") if p.strip()]
        if len(parts) == 2:
            SECURE_PROXY_SSL_HEADER = (parts[0], parts[1])

    SECURE_SSL_REDIRECT = _bool_env("SECURE_SSL_REDIRECT", True)
    SESSION_COOKIE_SECURE = _bool_env("SESSION_COOKIE_SECURE", True)
    CSRF_COOKIE_SECURE = _bool_env("CSRF_COOKIE_SECURE", True)
    SECURE_HSTS_SECONDS = int(os.getenv("SECURE_HSTS_SECONDS", "31536000"))
    SECURE_CONTENT_TYPE_NOSNIFF = _bool_env("SECURE_CONTENT_TYPE_NOSNIFF", True)

    # Startup Validation
    localhost_hosts = {"127.0.0.1", "localhost"}
    if not ALLOWED_HOSTS or set(ALLOWED_HOSTS).issubset(localhost_hosts):
        raise ValueError(
            "Production configuration error: DJANGO_ALLOWED_HOSTS contains only localhost defaults. "
            "Configure a valid production domain in DJANGO_ALLOWED_HOSTS when DEBUG=False."
        )

    localhost_cors = {"http://localhost:5173", "http://127.0.0.1:5173"}
    if not CORS_ALLOWED_ORIGINS or set(CORS_ALLOWED_ORIGINS).issubset(localhost_cors):
        raise ValueError(
            "Production configuration error: CORS_ALLOWED_ORIGINS contains only localhost defaults. "
            "Configure a valid production frontend origin in CORS_ALLOWED_ORIGINS when DEBUG=False."
        )

    if EMAIL_HOST.strip().lower() in ("localhost", "127.0.0.1"):
        raise ValueError(
            "Production configuration error: EMAIL_HOST is set to localhost. "
            "Configure a valid production SMTP host in EMAIL_HOST when DEBUG=False."
        )
