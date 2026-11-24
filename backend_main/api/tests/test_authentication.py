
from django.core.cache import cache
from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token

from api.models import StudentProfile, ProfessionalProfile


User = get_user_model()


class AuthenticationTests(APITestCase):

    def setUp(self):
        cache.clear()
        self.register_url = reverse("register")
        self.login_url = reverse("login")
        self.logout_url = reverse("logout")

        self.password = "RovexStrongPass!2026"

    def tearDown(self):
        cache.clear()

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

    # ------------------------------------------
    # FIRST NAME & LAST NAME TESTS
    # ------------------------------------------

    def test_registration_with_first_name_and_last_name(self):
        response = self.client.post(
            self.register_url,
            {
                "username": "named_user",
                "email": "named@example.com",
                "first_name": "Jane",
                "last_name": "Doe",
                "password": self.password,
                "password_confirm": self.password,
                "account_type": "student",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="named_user")
        self.assertEqual(user.first_name, "Jane")
        self.assertEqual(user.last_name, "Doe")

    def test_profile_update_accepts_names_and_returns_them(self):
        user = User.objects.create_user(
            username="profile_name_user",
            email="pname@example.com",
            first_name="InitialFirst",
            last_name="InitialLast",
            password=self.password,
            account_type="student",
            email_verified=True,
        )
        StudentProfile.objects.create(user=user, college_name="Tech University")

        self.client.force_authenticate(user=user)

        # GET /api/profile/me/ returns first_name and last_name and is_staff
        get_resp = self.client.get("/api/profile/me/")
        self.assertEqual(get_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(get_resp.data["first_name"], "InitialFirst")
        self.assertEqual(get_resp.data["last_name"], "InitialLast")
        self.assertIn("is_staff", get_resp.data)
        self.assertFalse(get_resp.data["is_staff"])

        # PATCH /api/profile/me/ updates names and returns them
        patch_resp = self.client.patch(
            "/api/profile/me/",
            {
                "first_name": "UpdatedFirst",
                "last_name": "UpdatedLast",
                "college_name": "State University",
            },
            format="json",
        )
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.data["first_name"], "UpdatedFirst")
        self.assertEqual(patch_resp.data["last_name"], "UpdatedLast")
        self.assertIn("is_staff", patch_resp.data)
        self.assertFalse(patch_resp.data["is_staff"])

        user.refresh_from_db()
        self.assertEqual(user.first_name, "UpdatedFirst")
        self.assertEqual(user.last_name, "UpdatedLast")



# ===========================================================================
# SECURITY: Protected Account Fields
# ===========================================================================

class ProtectedAccountFieldsTests(APITestCase):
    """
    Regression tests verifying that ordinary users cannot elevate their
    privileges through POST (register) or PATCH (profile update) requests.

    Protected fields: is_staff, is_superuser, is_active, groups,
                      user_permissions.
    """

    def setUp(self):
        cache.clear()
        self.password = "RovexSecurePass!2026"
        self.register_url = reverse("register")

        self.user = User.objects.create_user(
            username="privilege_test_user",
            email="privilege@example.com",
            password=self.password,
            account_type="student",
            email_verified=True,
        )
        from api.models import StudentProfile
        StudentProfile.objects.get_or_create(user=self.user)

    def tearDown(self):
        cache.clear()

    # ------------------------------------------------------------------
    # Registration cannot grant elevated privileges
    # ------------------------------------------------------------------

    def test_registration_cannot_set_is_staff(self):
        """Registering with is_staff=True must not create a staff user."""
        response = self.client.post(
            self.register_url,
            {
                "username": "staff_attempt",
                "email": "staffattempt@example.com",
                "password": self.password,
                "password_confirm": self.password,
                "account_type": "student",
                "is_staff": True,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="staff_attempt")
        self.assertFalse(user.is_staff, "is_staff must be False after registration.")

    def test_registration_cannot_set_is_superuser(self):
        """Registering with is_superuser=True must not create a superuser."""
        response = self.client.post(
            self.register_url,
            {
                "username": "super_attempt",
                "email": "superattempt@example.com",
                "password": self.password,
                "password_confirm": self.password,
                "account_type": "student",
                "is_superuser": True,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="super_attempt")
        self.assertFalse(user.is_superuser, "is_superuser must be False after registration.")

    def test_registration_cannot_deactivate_account_at_creation(self):
        """Registering with is_active=False must still create an active user."""
        response = self.client.post(
            self.register_url,
            {
                "username": "inactive_attempt",
                "email": "inactiveattempt@example.com",
                "password": self.password,
                "password_confirm": self.password,
                "account_type": "student",
                "is_active": False,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="inactive_attempt")
        self.assertTrue(user.is_active, "is_active must be True after normal registration.")

    # ------------------------------------------------------------------
    # Profile PATCH cannot grant elevated privileges
    # ------------------------------------------------------------------

    def test_profile_patch_cannot_set_is_staff(self):
        """PATCH /api/profile/me/ with is_staff=True must not make the user staff."""
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(
            "/api/profile/me/",
            {"is_staff": True},
            format="json",
        )
        # The response should still be 200 (field is silently ignored)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_staff, "is_staff must remain False after PATCH.")

    def test_profile_patch_cannot_set_is_superuser(self):
        """PATCH /api/profile/me/ with is_superuser=True must be ignored."""
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(
            "/api/profile/me/",
            {"is_superuser": True},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_superuser)

    def test_profile_patch_cannot_deactivate_account(self):
        """PATCH /api/profile/me/ with is_active=False must be ignored."""
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(
            "/api/profile/me/",
            {"is_active": False},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_active, "is_active must remain True after PATCH.")

from unittest.mock import patch
import smtplib


class RegistrationEmailFailureTests(APITestCase):

    def setUp(self):
        cache.clear()

    @patch("api.views.send_verification_email", side_effect=smtplib.SMTPException("SMTP connection timed out"))
    def test_registration_survives_smtp_failure(self, mock_send):
        """
        When send_mail raises an SMTP error during registration, the account
        must still be created, returning 201 Created with a clear message and
        never producing an unhandled 500 error.
        """
        response = self.client.post(
            reverse("register"),
            {
                "username": "smtp_reg_user",
                "email": "smtpreg@example.com",
                "password": "Password123!",
                "password_confirm": "Password123!",
                "account_type": "student",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "partial_success")
        self.assertIn("message", response.data)
        self.assertTrue(User.objects.filter(username="smtp_reg_user").exists())
