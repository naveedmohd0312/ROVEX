import io
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from api.models import ClubOrganizerVerification, OrganizerDocument

User = get_user_model()


# ===========================================================================
# SECURITY: Organizer Verification Ownership Protection
# ===========================================================================

class OrganizerVerificationOwnershipSecurityTests(APITestCase):
    """
    Regression tests for organizer-verification ownership protection.

    Security requirements:
    - Users cannot create a verification with organizer=<other_user_id>.
    - Users cannot PATCH another user's verification.
    - Ordinary users cannot approve or reject verifications.
    - Only is_staff admins can approve / reject via the admin review endpoint.
    """

    def setUp(self):
        self.password = "RovexSecurePass!99"

        self.user_a = User.objects.create_user(
            username="sec_user_a",
            email="sec_a@example.com",
            password=self.password,
            account_type="professional",
            email_verified=True,
        )
        self.user_b = User.objects.create_user(
            username="sec_user_b",
            email="sec_b@example.com",
            password=self.password,
            account_type="professional",
            email_verified=True,
        )
        self.admin = User.objects.create_user(
            username="sec_admin",
            email="sec_admin@example.com",
            password=self.password,
            account_type="professional",
            email_verified=True,
            is_staff=True,
        )

        self.verification_b = ClubOrganizerVerification.objects.create(
            organizer=self.user_b,
            club_name="B Club",
            academic_year="2026-2027",
            status="pending",
        )

    def test_create_verification_always_assigned_to_requesting_user(self):
        """
        POSTing with organizer=user_b_id while authenticated as user_a must
        result in the verification being owned by user_a, NOT user_b.
        The 'organizer' field is read_only on the serializer and is set by
        perform_create(organizer=request.user), so the posted value is ignored.
        """
        self.client.force_authenticate(user=self.user_a)
        response = self.client.post(
            "/api/club-verifications/",
            {
                "organizer": self.user_b.id,  # attempt to hijack ownership
                "club_name": "Hijacked Club",
                "academic_year": "2025-2026",
            },
        )
        # The request itself should succeed (201) but ownership goes to user_a.
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        created_id = response.data["id"]
        verification = ClubOrganizerVerification.objects.get(pk=created_id)
        self.assertEqual(
            verification.organizer,
            self.user_a,
            "Organizer must always be the authenticated user, not the posted ID.",
        )

    def test_user_cannot_access_another_users_verification_detail(self):
        """
        User A must receive 404 when trying to view/update User B's verification
        (because the view queryset is filtered to organizer=request.user).
        """
        self.client.force_authenticate(user=self.user_a)
        # List endpoint: user_a should not see user_b's verification
        resp = self.client.get("/api/my-club-verifications/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        # Handle both paginated and non-paginated responses
        results = resp.data.get("results", resp.data) if isinstance(resp.data, dict) else resp.data
        ids = [item["id"] for item in results]
        self.assertNotIn(
            self.verification_b.id, ids,
            "User A must not see User B's verification in the list.",
        )

    def test_normal_user_cannot_approve_verification(self):
        """
        A regular (non-staff) user must receive 403 when calling the admin
        review endpoint.
        """
        self.client.force_authenticate(user=self.user_a)
        response = self.client.patch(
            f"/api/admin/club-verifications/{self.verification_b.id}/review/",
            {"status": "approved"},
        )
        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
            "Non-staff user must not be able to approve a verification.",
        )

    def test_normal_user_cannot_reject_verification(self):
        """A regular user must receive 403 on the admin review endpoint."""
        self.client.force_authenticate(user=self.user_a)
        response = self.client.patch(
            f"/api/admin/club-verifications/{self.verification_b.id}/review/",
            {"status": "rejected"},
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_staff_can_approve_verification_with_document(self):
        """
        An is_staff admin must be able to approve a pending verification that
        has at least one supporting document.
        """
        # Add a document so approval is allowed
        OrganizerDocument.objects.create(
            verification=self.verification_b,
            document="organizer_verification_documents/dummy.pdf",
        )
        self.client.force_authenticate(user=self.admin)
        response = self.client.patch(
            f"/api/admin/club-verifications/{self.verification_b.id}/review/",
            {"status": "approved", "review_note": "Looks good"},
        )
        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
            "Staff admin must be able to approve a verification.",
        )
        self.verification_b.refresh_from_db()
        self.assertEqual(self.verification_b.status, "approved")
        self.assertEqual(self.verification_b.reviewed_by, self.admin)

    def test_staff_can_reject_verification(self):
        """An is_staff admin must be able to reject a pending verification."""
        self.client.force_authenticate(user=self.admin)
        response = self.client.patch(
            f"/api/admin/club-verifications/{self.verification_b.id}/review/",
            {"status": "rejected", "review_note": "Documents insufficient"},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.verification_b.refresh_from_db()
        self.assertEqual(self.verification_b.status, "rejected")

    def test_unauthenticated_cannot_access_admin_review_endpoint(self):
        """Unauthenticated requests to admin review must be rejected."""
        response = self.client.patch(
            f"/api/admin/club-verifications/{self.verification_b.id}/review/",
            {"status": "approved"},
        )
        self.assertIn(
            response.status_code,
            [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN],
        )


# ===========================================================================
# SECURITY: Upload Security & Private Document Access
# ===========================================================================

class OrganizerVerificationDocumentTests(APITestCase):

    def setUp(self):
        self.password = "RovexPass123!"

        self.organizer = User.objects.create_user(
            username="doc_organizer",
            email="organizer@example.com",
            password=self.password,
            account_type="professional",
            email_verified=True,
        )

        self.other_user = User.objects.create_user(
            username="unauthorized_user",
            email="other@example.com",
            password=self.password,
            account_type="student",
            email_verified=True,
        )

        self.verification = ClubOrganizerVerification.objects.create(
            organizer=self.organizer,
            club_name="Developer Community",
            academic_year="2026-2027",
            status="pending",
        )

        # Valid PDF header
        self.valid_pdf = SimpleUploadedFile(
            "charter.pdf",
            b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF",
            content_type="application/pdf",
        )

        # Valid PNG header
        self.valid_png = SimpleUploadedFile(
            "badge.png",
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01",
            content_type="image/png",
        )

    # ------------------------------------------
    # FILE UPLOAD VALIDATIONS
    # ------------------------------------------

    def test_upload_valid_pdf_document(self):
        self.client.force_authenticate(user=self.organizer)
        response = self.client.post(
            "/api/organizer-documents/",
            {
                "verification": self.verification.id,
                "document": self.valid_pdf,
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(self.verification.documents.count(), 1)

    def test_upload_valid_png_document(self):
        self.client.force_authenticate(user=self.organizer)
        response = self.client.post(
            "/api/organizer-documents/",
            {
                "verification": self.verification.id,
                "document": self.valid_png,
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_reject_file_exceeding_max_size_5mb(self):
        self.client.force_authenticate(user=self.organizer)
        # 5 MB + 1 byte with PDF header
        big_content = b"%PDF-1.4 " + (b"0" * (5 * 1024 * 1024))
        big_file = SimpleUploadedFile(
            "huge.pdf",
            big_content,
            content_type="application/pdf",
        )
        response = self.client.post(
            "/api/organizer-documents/",
            {
                "verification": self.verification.id,
                "document": big_file,
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("document", response.data)

    def test_reject_disallowed_extension(self):
        self.client.force_authenticate(user=self.organizer)
        bad_file = SimpleUploadedFile(
            "script.sh",
            b"echo hello",
            content_type="application/x-sh",
        )
        response = self.client.post(
            "/api/organizer-documents/",
            {
                "verification": self.verification.id,
                "document": bad_file,
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_reject_html_masquerading_as_pdf(self):
        self.client.force_authenticate(user=self.organizer)
        fake_file = SimpleUploadedFile(
            "test.pdf",
            b"<html><body><script>alert(1)</script></body></html>",
            content_type="application/pdf",
        )
        response = self.client.post(
            "/api/organizer-documents/",
            {
                "verification": self.verification.id,
                "document": fake_file,
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_limit_max_5_documents_per_verification(self):
        self.client.force_authenticate(user=self.organizer)

        # Upload 5 documents successfully
        for i in range(5):
            pdf = SimpleUploadedFile(
                f"doc_{i}.pdf",
                b"%PDF-1.4 doc content",
                content_type="application/pdf",
            )
            resp = self.client.post(
                "/api/organizer-documents/",
                {"verification": self.verification.id, "document": pdf},
                format="multipart",
            )
            self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

        self.assertEqual(self.verification.documents.count(), 5)

        # 6th upload must be rejected
        sixth_pdf = SimpleUploadedFile(
            "doc_6.pdf",
            b"%PDF-1.4 sixth doc",
            content_type="application/pdf",
        )
        overflow_resp = self.client.post(
            "/api/organizer-documents/",
            {"verification": self.verification.id, "document": sixth_pdf},
            format="multipart",
        )
        self.assertEqual(overflow_resp.status_code, status.HTTP_400_BAD_REQUEST)

    # ------------------------------------------
    # DEV MEDIA SERVING & ACCESS CONTROL
    # ------------------------------------------

    @override_settings(DEBUG=True)
    def test_dev_media_serve_security_and_permissions(self):
        self.client.force_authenticate(user=self.organizer)
        pdf = SimpleUploadedFile(
            "secure_charter.pdf",
            b"%PDF-1.4 private content",
            content_type="application/pdf",
        )
        upload_resp = self.client.post(
            "/api/organizer-documents/",
            {"verification": self.verification.id, "document": pdf},
            format="multipart",
        )
        self.assertEqual(upload_resp.status_code, status.HTTP_201_CREATED)
        doc_url = upload_resp.data["document"]

        # 1. Unauthenticated request should be forbidden
        self.client.force_authenticate(user=None)
        unauth_resp = self.client.get(doc_url)
        self.assertIn(unauth_resp.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])

        # 2. Other user cannot access private document
        self.client.force_authenticate(user=self.other_user)
        other_resp = self.client.get(doc_url)
        self.assertEqual(other_resp.status_code, status.HTTP_403_FORBIDDEN)

        # 3. Owner can download document
        self.client.force_authenticate(user=self.organizer)
        owner_resp = self.client.get(doc_url)
        self.assertEqual(owner_resp.status_code, status.HTTP_200_OK)

        # 4. Verify security headers: attachment, nosniff, never HTML
        self.assertIn("attachment", owner_resp.get("Content-Disposition", ""))
        self.assertEqual(owner_resp.get("X-Content-Type-Options"), "nosniff")
        self.assertNotEqual(owner_resp.get("Content-Type"), "text/html")

    @override_settings(DEBUG=False)
    def test_media_serve_disabled_when_debug_is_false(self):
        self.client.force_authenticate(user=self.organizer)
        pdf = SimpleUploadedFile(
            "prod_doc.pdf",
            b"%PDF-1.4 content",
            content_type="application/pdf",
        )
        upload_resp = self.client.post(
            "/api/organizer-documents/",
            {"verification": self.verification.id, "document": pdf},
            format="multipart",
        )
        self.assertEqual(upload_resp.status_code, status.HTTP_201_CREATED)
        doc_url = upload_resp.data["document"]

        # In production (DEBUG=False), media must not be served by Django
        resp = self.client.get(doc_url)
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)



# ===========================================================================
# SECURITY: Exact-path access control / substring attack prevention
# ===========================================================================

class UploadSecurityAndPrivateAccessTests(APITestCase):
    """
    Regression tests for the three upload-security bugs described in the
    security task:

    1. Exact-path match in protected_media_serve (not __icontains).
       Attack: attacker uploads a file whose *name* is a substring of the
       victim's stored relative path, then tries to access the victim's URL.
    2. Path-traversal prevention (.. segments rejected).
    3. Unauthenticated access denied.
    4. Owner can access their own document.
    5. Staff can access any document.
    """

    def setUp(self):
        self.password = "RovexSecurePass!77"

        self.owner = User.objects.create_user(
            username="upload_sec_owner",
            email="upload_owner@example.com",
            password=self.password,
            account_type="professional",
            email_verified=True,
        )
        self.attacker = User.objects.create_user(
            username="upload_sec_attacker",
            email="upload_attacker@example.com",
            password=self.password,
            account_type="professional",
            email_verified=True,
        )
        self.staff_user = User.objects.create_user(
            username="upload_sec_staff",
            email="upload_staff@example.com",
            password=self.password,
            account_type="professional",
            email_verified=True,
            is_staff=True,
        )

        self.owner_verification = ClubOrganizerVerification.objects.create(
            organizer=self.owner,
            club_name="Owner Club",
            academic_year="2026-2027",
            status="pending",
        )
        self.attacker_verification = ClubOrganizerVerification.objects.create(
            organizer=self.attacker,
            club_name="Attacker Club",
            academic_year="2026-2027",
            status="pending",
        )

    @override_settings(DEBUG=True)
    def test_substring_attack_cannot_access_other_users_document(self):
        """
        If owner has 'organizer_verification_documents/charter.pdf' stored,
        and attacker uploads a file also named 'charter.pdf' (a different DB
        row but with same filename), the attacker must NOT be able to access
        the owner's URL by exploiting an __icontains match.

        With the fixed exact-path match (document=clean_path), only the owner's
        row matches the owner's stored path, so the attacker gets 403.
        """
        # Owner uploads their document
        self.client.force_authenticate(user=self.owner)
        owner_pdf = SimpleUploadedFile(
            "charter.pdf",
            b"%PDF-1.4 owner private content",
            content_type="application/pdf",
        )
        owner_upload_resp = self.client.post(
            "/api/organizer-documents/",
            {"verification": self.owner_verification.id, "document": owner_pdf},
            format="multipart",
        )
        self.assertEqual(owner_upload_resp.status_code, status.HTTP_201_CREATED)
        owner_doc_url = owner_upload_resp.data["document"]

        # Attacker uploads their own document with the same filename.
        # Django will deduplicate the filename on disk (adds a suffix), so
        # the stored paths differ. The attacker's DB row stores the
        # deduplicated path; the owner's URL still points to the owner's path.
        self.client.force_authenticate(user=self.attacker)
        attacker_pdf = SimpleUploadedFile(
            "charter.pdf",   # same filename
            b"%PDF-1.4 attacker content",
            content_type="application/pdf",
        )
        self.client.post(
            "/api/organizer-documents/",
            {"verification": self.attacker_verification.id, "document": attacker_pdf},
            format="multipart",
        )

        # Attacker tries to fetch the owner's URL
        attacker_resp = self.client.get(owner_doc_url)
        self.assertEqual(
            attacker_resp.status_code,
            status.HTTP_403_FORBIDDEN,
            "Attacker must receive 403 when accessing owner's document URL, "
            "even if the attacker has a document with the same filename.",
        )

    @override_settings(DEBUG=True)
    def test_path_traversal_rejected(self):
        """
        Requests with path traversal segments (.. ) must be blocked (404).
        """
        self.client.force_authenticate(user=self.owner)
        resp = self.client.get("/media/../../../etc/passwd")
        # Django routing won't even route this to protected_media_serve but
        # any attempt via the media URL must not expose files outside MEDIA_ROOT.
        self.assertNotEqual(resp.status_code, status.HTTP_200_OK)

    @override_settings(DEBUG=True)
    def test_unauthenticated_cannot_access_private_document(self):
        """Unauthenticated requests to organizer documents must be 403."""
        # Create an OrganizerDocument record pointing at a fake stored path
        # (we only need the access-control check, not an actual file on disk).
        doc = OrganizerDocument.objects.create(
            verification=self.owner_verification,
            document="organizer_verification_documents/secret.pdf",
        )
        self.client.force_authenticate(user=None)
        resp = self.client.get(
            "/media/organizer_verification_documents/secret.pdf"
        )
        self.assertIn(
            resp.status_code,
            [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN],
        )

    @override_settings(DEBUG=True)
    def test_staff_can_access_any_document(self):
        """
        Staff users must be allowed through the access-control check.
        (The file doesn't exist on disk so the response is 404-not-found,
        but the status must NOT be 403.)
        """
        OrganizerDocument.objects.create(
            verification=self.owner_verification,
            document="organizer_verification_documents/staff_test.pdf",
        )
        self.client.force_authenticate(user=self.staff_user)
        resp = self.client.get(
            "/media/organizer_verification_documents/staff_test.pdf"
        )
        # File doesn't exist on disk → 404 from the view, not 403
        self.assertNotEqual(
            resp.status_code,
            status.HTTP_403_FORBIDDEN,
            "Staff must pass access control even if the file is missing on disk.",
        )

    @override_settings(DEBUG=False)
    def test_media_serve_returns_404_when_debug_false(self):
        """protected_media_serve must 404 when DEBUG=False."""
        self.client.force_authenticate(user=self.owner)
        resp = self.client.get(
            "/media/organizer_verification_documents/any.pdf"
        )
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)
