"""
Test-only settings. Uses SQLite in-memory so we never touch Supabase.
Load with:
  DJANGO_SETTINGS_MODULE=config.test_settings DJANGO_SECRET_KEY=test-key-local
"""

import tempfile

from .settings import *  # noqa: F401, F403

# ---------------------------------------------------------------------------
# Database — isolated SQLite, never Supabase
# ---------------------------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

# ---------------------------------------------------------------------------
# Email — in-memory backend, no real sending
# ---------------------------------------------------------------------------
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

# ---------------------------------------------------------------------------
# Media — temporary directory, cleaned up after tests
# ---------------------------------------------------------------------------
MEDIA_ROOT = tempfile.mkdtemp()

# ---------------------------------------------------------------------------
# Debug must be True so protected_media_serve works in upload tests.
# Individual tests can override with @override_settings(DEBUG=False).
# ---------------------------------------------------------------------------
DEBUG = True

# ---------------------------------------------------------------------------
# Password hashers — fast hasher for test speed
# ---------------------------------------------------------------------------
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

# ---------------------------------------------------------------------------
# Throttle rates — keep the real production rates so throttle tests pass.
# Tests that make many requests (non-throttle tests) use cache.clear() in
# setUp / tearDown to reset the rate-limit counters between test methods.
# ---------------------------------------------------------------------------
# (Do not override REST_FRAMEWORK throttle rates here — use production values)
