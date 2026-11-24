from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core import mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

User = get_user_model()


class PasswordResetTests(APITestCase):

    def setUp(self):
        self.password = "InitialPass123!"
        self.user = User.objects.create_user(
            username="reset_user",
            email="reset@example.com",
            password=self.password,
            email_verified=True,
        )
        self.token = Token.objects.create(user=self.user)

    def test_password_reset_request(self):
        mail.outbox.clear()
        response = self.client.post(
            "/api/auth/password-reset/",
            {"email": "reset@example.com"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("ROVEX Password Reset", mail.outbox[0].subject)

    def test_password_reset_confirm_happy_path(self):
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = PasswordResetTokenGenerator().make_token(self.user)
        new_password = "BrandNewStrongPass2026!"

        response = self.client.post(
            "/api/auth/password-reset/confirm/",
            {
                "uid": uid,
                "token": token,
                "new_password": new_password,
                "confirm_password": new_password,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Verify new password works
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new_password))

        # Verify old auth token was deleted
        self.assertFalse(Token.objects.filter(user=self.user).exists())

    def test_password_reset_confirm_invalid_token(self):
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        response = self.client.post(
            "/api/auth/password-reset/confirm/",
            {
                "uid": uid,
                "token": "invalid-token-123",
                "new_password": "BrandNewStrongPass2026!",
                "confirm_password": "BrandNewStrongPass2026!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


from unittest.mock import patch
import smtplib


class PasswordResetEmailFailureTests(APITestCase):

    def setUp(self):
        self.password = "RovexPass123!"
        self.user = User.objects.create_user(
            username="reset_smtp_user",
            email="reset_smtp@example.com",
            password=self.password,
            email_verified=True,
        )

    @patch("api.views.send_mail", side_effect=smtplib.SMTPException("SMTP host unreachable"))
    def test_password_reset_survives_smtp_failure(self, mock_send):
        response = self.client.post(
            "/api/auth/password-reset/",
            {"email": "reset_smtp@example.com"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("message", response.data)
