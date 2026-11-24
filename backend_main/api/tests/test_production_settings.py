import os
from unittest.mock import patch
from django.test import SimpleTestCase


class ProductionSettingsAndValidationTests(SimpleTestCase):
    """
    Tests for Area 2 (.env loading) and Area 6 (production settings & validation).
    """

    def test_production_validation_rejects_localhost_allowed_hosts(self):
        """
        When DEBUG=False, settings must reject ALLOWED_HOSTS if only localhost defaults are set.
        """
        env = {
            "DJANGO_SECRET_KEY": "test-prod-key",
            "DJANGO_DEBUG": "False",
            "DJANGO_ALLOWED_HOSTS": "127.0.0.1,localhost",
            "CORS_ALLOWED_ORIGINS": "https://rovex.example.com",
            "EMAIL_HOST": "smtp.example.com",
        }
        with patch.dict(os.environ, env, clear=True):
            import importlib
            import config.settings
            with self.assertRaises(ValueError) as ctx:
                importlib.reload(config.settings)
            self.assertIn("DJANGO_ALLOWED_HOSTS", str(ctx.exception))
            # Verify no secret leaked
            self.assertNotIn("test-prod-key", str(ctx.exception))

    def test_production_validation_rejects_localhost_cors(self):
        """
        When DEBUG=False, settings must reject CORS_ALLOWED_ORIGINS if only localhost defaults are set.
        """
        env = {
            "DJANGO_SECRET_KEY": "test-prod-key",
            "DJANGO_DEBUG": "False",
            "DJANGO_ALLOWED_HOSTS": "api.rovex.example.com",
            "CORS_ALLOWED_ORIGINS": "http://localhost:5173",
            "EMAIL_HOST": "smtp.example.com",
        }
        with patch.dict(os.environ, env, clear=True):
            import importlib
            import config.settings
            with self.assertRaises(ValueError) as ctx:
                importlib.reload(config.settings)
            self.assertIn("CORS_ALLOWED_ORIGINS", str(ctx.exception))

    def test_production_validation_rejects_localhost_email_host(self):
        """
        When DEBUG=False, settings must reject EMAIL_HOST if set to localhost.
        """
        env = {
            "DJANGO_SECRET_KEY": "test-prod-key",
            "DJANGO_DEBUG": "False",
            "DJANGO_ALLOWED_HOSTS": "api.rovex.example.com",
            "CORS_ALLOWED_ORIGINS": "https://rovex.example.com",
            "EMAIL_HOST": "localhost",
        }
        with patch.dict(os.environ, env, clear=True):
            import importlib
            import config.settings
            with self.assertRaises(ValueError) as ctx:
                importlib.reload(config.settings)
            self.assertIn("EMAIL_HOST", str(ctx.exception))

    def test_production_security_settings_applied(self):
        """
        When DEBUG=False with valid config, all required security headers are set.
        """
        env = {
            "DJANGO_SECRET_KEY": "test-prod-key",
            "DJANGO_DEBUG": "False",
            "DJANGO_ALLOWED_HOSTS": "api.rovex.example.com",
            "CORS_ALLOWED_ORIGINS": "https://rovex.example.com",
            "EMAIL_HOST": "smtp.sendgrid.net",
            "SECURE_SSL_REDIRECT": "True",
            "SESSION_COOKIE_SECURE": "True",
            "CSRF_COOKIE_SECURE": "True",
            "SECURE_HSTS_SECONDS": "31536000",
            "SECURE_CONTENT_TYPE_NOSNIFF": "True",
        }
        with patch.dict(os.environ, env, clear=True):
            import importlib
            import config.settings
            mod = importlib.reload(config.settings)
            self.assertTrue(mod.SECURE_SSL_REDIRECT)
            self.assertTrue(mod.SESSION_COOKIE_SECURE)
            self.assertTrue(mod.CSRF_COOKIE_SECURE)
            self.assertEqual(mod.SECURE_HSTS_SECONDS, 31536000)
            self.assertTrue(mod.SECURE_CONTENT_TYPE_NOSNIFF)
            self.assertEqual(mod.SECURE_PROXY_SSL_HEADER, ("HTTP_X_FORWARDED_PROTO", "https"))

    def tearDown(self):
        # Reload settings back to normal test environment
        import importlib
        import config.settings
        importlib.reload(config.settings)
