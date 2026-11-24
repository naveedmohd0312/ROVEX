from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class ThrottlingAndSettingsTests(APITestCase):

    def setUp(self):
        cache.clear()
        self.password = "RovexPass123!"

        self.user = User.objects.create_user(
            username="throttle_user",
            email="throttle@example.com",
            password=self.password,
            email_verified=True,
        )

    def tearDown(self):
        cache.clear()

    # ------------------------------------------
    # SCOPED THROTTLING (Login 20/min, Resend 5/min)
    # ------------------------------------------

    def test_login_throttling_after_20_requests(self):
        login_url = "/api/auth/login/"
        payload = {"username": "throttle_user", "password": "WrongPassword"}

        # 20 requests should pass through to view
        for _ in range(20):
            resp = self.client.post(login_url, payload, format="json")
            self.assertNotEqual(resp.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

        # 21st request should be throttled (429)
        throttled_resp = self.client.post(login_url, payload, format="json")
        self.assertEqual(throttled_resp.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    def test_login_throttling_scoped_by_ip_and_username(self):
        """
        Students sharing the same campus IP but with different usernames
        should not block each other.
        """
        login_url = "/api/auth/login/"

        # User A exhausts their 20 attempts
        for _ in range(20):
            self.client.post(login_url, {"username": "student_a", "password": "WrongPassword"}, format="json")

        # User A's 21st request is throttled
        resp_a = self.client.post(login_url, {"username": "student_a", "password": "WrongPassword"}, format="json")
        self.assertEqual(resp_a.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

        # User B on the same IP can still attempt login
        resp_b = self.client.post(login_url, {"username": "student_b", "password": "WrongPassword"}, format="json")
        self.assertNotEqual(resp_b.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    def test_resend_verification_throttling(self):
        resend_url = "/api/auth/resend-verification/"
        payload = {"email": "throttle@example.com"}

        for _ in range(5):
            resp = self.client.post(resend_url, payload, format="json")
            self.assertNotEqual(resp.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

        throttled_resp = self.client.post(resend_url, payload, format="json")
        self.assertEqual(throttled_resp.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    # ------------------------------------------
    # SETTINGS CONFIGURATION TESTS
    # ------------------------------------------

    def test_cors_configuration(self):
        self.assertIn("corsheaders", settings.INSTALLED_APPS)
        self.assertEqual(settings.MIDDLEWARE[0], "corsheaders.middleware.CorsMiddleware")
        self.assertTrue(hasattr(settings, "CORS_ALLOWED_ORIGINS"))
        self.assertIn("http://localhost:5173", settings.CORS_ALLOWED_ORIGINS)

    def test_media_and_debug_settings(self):
        self.assertTrue(hasattr(settings, "MEDIA_ROOT"))
        self.assertTrue(hasattr(settings, "MEDIA_URL"))
        # Verify MEDIA_ROOT is outside project root
        self.assertFalse(str(settings.MEDIA_ROOT).startswith(str(settings.PROJECT_ROOT)))
        self.assertIn("rest_framework.throttling.AnonRateThrottle", settings.REST_FRAMEWORK["DEFAULT_THROTTLE_CLASSES"])
        self.assertEqual(settings.REST_FRAMEWORK["PAGE_SIZE"], 20)



    def test_registration_throttling_after_5_requests(self):
        register_url = "/api/auth/register/"
        for i in range(5):
            resp = self.client.post(register_url, {
                "username": f"user_{i}",
                "email": f"user_{i}@example.com",
                "password": "Password123!",
                "password_confirm": "Password123!",
                "account_type": "student",
            }, format="json")
            self.assertNotEqual(resp.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

        throttled_resp = self.client.post(register_url, {
            "username": "user_overflow",
            "email": "user_overflow@example.com",
            "password": "Password123!",
            "password_confirm": "Password123!",
            "account_type": "student",
        }, format="json")
        self.assertEqual(throttled_resp.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    def test_cache_settings(self):
        self.assertIn("default", settings.CACHES)
        # Default cache should not be a database cache table
        self.assertNotIn("DatabaseCache", settings.CACHES["default"]["BACKEND"])
