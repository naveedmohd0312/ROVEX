
from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token

from api.models import StudentProfile, ProfessionalProfile


User = get_user_model()


class AuthenticationTests(APITestCase):

    def setUp(self):
        self.register_url = reverse("register")
        self.login_url = reverse("login")
        self.logout_url = reverse("logout")

        self.password = "RovexStrongPass!2026"

    # ------------------------------------------
    # REGISTRATION TESTS
    # ------------------------------------------

    def test_student_registration(self):
        response = self.client.post(
            self.register_url,
            {
                "username": "student_test",
                "email": "student@example.com",
                "password": self.password,
                "password_confirm": self.password,
                "account_type": "student",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        user = User.objects.get(username="student_test")

        self.assertEqual(user.account_type, "student")
        self.assertFalse(user.email_verified)

        self.assertTrue(
            StudentProfile.objects.filter(user=user).exists()
        )
        self.assertFalse(
            ProfessionalProfile.objects.filter(user=user).exists()
        )

    def test_professional_registration(self):
        response = self.client.post(
            self.register_url,
            {
                "username": "professional_test",
                "email": "professional@example.com",
                "password": self.password,
                "password_confirm": self.password,
                "account_type": "professional",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        user = User.objects.get(username="professional_test")

        self.assertEqual(user.account_type, "professional")
        self.assertFalse(user.email_verified)

        self.assertTrue(
            ProfessionalProfile.objects.filter(user=user).exists()
        )
        self.assertFalse(
            StudentProfile.objects.filter(user=user).exists()
        )

    def test_duplicate_username_registration(self):
        User.objects.create_user(
            username="existing_user",
            email="existing@example.com",
            password=self.password,
        )

        response = self.client.post(
            self.register_url,
            {
                "username": "existing_user",
                "email": "another@example.com",
                "password": self.password,
                "password_confirm": self.password,
                "account_type": "student",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_email_registration(self):
        User.objects.create_user(
            username="existing_user",
            email="existing@example.com",
            password=self.password,
        )

        response = self.client.post(
            self.register_url,
            {
                "username": "another_user",
                "email": "existing@example.com",
                "password": self.password,
                "password_confirm": self.password,
                "account_type": "student",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_password_mismatch_registration(self):
        response = self.client.post(
            self.register_url,
            {
                "username": "mismatch_user",
                "email": "mismatch@example.com",
                "password": self.password,
                "password_confirm": "DifferentPassword!2026",
                "account_type": "student",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(
            User.objects.filter(username="mismatch_user").exists()
        )

    # ------------------------------------------
    # LOGIN TESTS
    # ------------------------------------------

    def test_login_with_unverified_email(self):
        User.objects.create_user(
            username="unverified_user",
            email="unverified@example.com",
            password=self.password,
            email_verified=False,
        )

        response = self.client.post(
            self.login_url,
            {
                "username": "unverified_user",
                "password": self.password,
            },
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("verify your email", str(response.data).lower())

    def test_login_with_verified_email(self):
        user = User.objects.create_user(
            username="verified_user",
            email="verified@example.com",
            password=self.password,
            email_verified=True,
        )

        response = self.client.post(
            self.login_url,
            {
                "username": "verified_user",
                "password": self.password,
            },
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)

        self.assertTrue(
            Token.objects.filter(user=user).exists()
        )

    def test_login_with_wrong_password(self):
        User.objects.create_user(
            username="wrong_password_user",
            email="wrongpassword@example.com",
            password=self.password,
            email_verified=True,
        )

        response = self.client.post(
            self.login_url,
            {
                "username": "wrong_password_user",
                "password": "IncorrectPassword!2026",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_with_nonexistent_user(self):
        response = self.client.post(
            self.login_url,
            {
                "username": "unknown_user",
                "password": self.password,
            },
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # ------------------------------------------
    # LOGOUT TESTS
    # ------------------------------------------

    def test_logout_authenticated_user(self):
        user = User.objects.create_user(
            username="logout_user",
            email="logout@example.com",
            password=self.password,
            email_verified=True,
        )

        token = Token.objects.create(user=user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

        response = self.client.post(self.logout_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(
            Token.objects.filter(user=user).exists()
        )

    def test_logout_unauthenticated_user(self):
        response = self.client.post(self.logout_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
