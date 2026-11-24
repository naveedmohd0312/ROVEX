from django.contrib.auth import get_user_model
from django.core import mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status
from rest_framework.test import APITestCase

from api.tokens import email_verification_token

User = get_user_model()


class EmailVerificationTests(APITestCase):

    def setUp(self):
        self.password = "RovexPass123!"

        self.unverified_user = User.objects.create_user(
            username="unverified_user",
            email="unverified@example.com",
            password=self.password,
            email_verified=False,
        )

        self.verified_user = User.objects.create_user(
            username="verified_user",
            email="verified@example.com",
            password=self.password,
            email_verified=True,
        )

    def test_resend_verification_happy_path(self):
        mail.outbox.clear()
        response = self.client.post(
            "/api/auth/resend-verification/",
            {"email": "unverified@example.com"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("message", response.data)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Verify your email", mail.outbox[0].subject)

    def test_resend_verification_generic_response_for_nonexistent_email(self):
        mail.outbox.clear()
        response = self.client.post(
            "/api/auth/resend-verification/",
            {"email": "nonexistent@example.com"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Identical message to avoid email enumeration
        self.assertIn("message", response.data)
        self.assertEqual(len(mail.outbox), 0)

    def test_resend_verification_generic_response_for_already_verified_email(self):
        mail.outbox.clear()
        response = self.client.post(
            "/api/auth/resend-verification/",
            {"email": "verified@example.com"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 0)

    def test_resend_verification_missing_email_returns_400(self):
        response = self.client.post(
            "/api/auth/resend-verification/",
            {},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_verify_email_happy_path(self):
        uid = urlsafe_base64_encode(force_bytes(self.unverified_user.pk))
        token = email_verification_token.make_token(self.unverified_user)

        response = self.client.get(f"/api/auth/verify-email/?uid={uid}&token={token}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.unverified_user.refresh_from_db()
        self.assertTrue(self.unverified_user.email_verified)


from unittest.mock import patch
import smtplib


class EmailFailureHandlingTests(APITestCase):

    def setUp(self):
        self.password = "RovexPass123!"
        self.user = User.objects.create_user(
            username="smtp_fail_user",
            email="smtp_fail@example.com",
            password=self.password,
            email_verified=False,
        )

    @patch("api.views.send_mail", side_effect=smtplib.SMTPException("Connection refused"))
    def test_resend_verification_survives_smtp_failure(self, mock_send):
        response = self.client.post(
            "/api/auth/resend-verification/",
            {"email": "smtp_fail@example.com"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("message", response.data)
