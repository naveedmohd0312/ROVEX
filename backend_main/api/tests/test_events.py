from datetime import timedelta
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from api.models import (
    ClubOrganizerVerification,
    Event,
    EventRegistration,
)

User = get_user_model()


class EventTests(APITestCase):

    def setUp(self):
        self.password = "RovexPass123!"

        # Professional user with approved verification
        self.pro_user = User.objects.create_user(
            username="event_organizer",
            email="organizer@example.com",
            password=self.password,
            account_type="professional",
            email_verified=True,
        )

        # Another professional user
        self.other_pro = User.objects.create_user(
            username="other_organizer",
            email="other@example.com",
            password=self.password,
            account_type="professional",
            email_verified=True,
        )

        # Student user
        self.student_user = User.objects.create_user(
            username="student_attendee",
            email="student@example.com",
            password=self.password,
            account_type="student",
            email_verified=True,
        )

        # Approved verification for pro_user
        self.approved_verification = ClubOrganizerVerification.objects.create(
            organizer=self.pro_user,
            club_name="AI Builders Club",
            academic_year="2026-2027",
            status="approved",
        )

        # Pending verification for pro_user
        self.pending_verification = ClubOrganizerVerification.objects.create(
            organizer=self.pro_user,
            club_name="Robotics Society",
            academic_year="2026-2027",
            status="pending",
        )

        # Approved verification for other_pro
        self.other_verification = ClubOrganizerVerification.objects.create(
            organizer=self.other_pro,
            club_name="Design Guild",
            academic_year="2026-2027",
            status="approved",
        )

        self.now = timezone.now()
        self.event_data = {
            "organizer_verification": self.approved_verification.id,
            "title": "AI Summit 2026",
            "description": "Annual student and professional summit.",
            "location": "Main Auditorium",
            "is_online": False,
            "start_date": (self.now + timedelta(days=10)).isoformat(),
            "end_date": (self.now + timedelta(days=12)).isoformat(),
            "registration_deadline": (self.now + timedelta(days=5)).isoformat(),
            "status": "upcoming",
        }

    # ------------------------------------------
    # CREATION & PERMISSIONS
    # ------------------------------------------

    def test_professional_with_approved_verification_can_create_event(self):
        self.client.force_authenticate(user=self.pro_user)
        response = self.client.post("/api/events/create/", self.event_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["title"], "AI Summit 2026")
        self.assertEqual(response.data["organizer_verification"], self.approved_verification.id)

    def test_student_cannot_create_event(self):
        self.client.force_authenticate(user=self.student_user)
        response = self.client.post("/api/events/create/", self.event_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_cannot_create_event_with_unapproved_verification(self):
        self.client.force_authenticate(user=self.pro_user)
        data = self.event_data.copy()
        data["organizer_verification"] = self.pending_verification.id
        response = self.client.post("/api/events/create/", data, format="json")
        self.assertIn(response.status_code, [status.HTTP_400_BAD_REQUEST, status.HTTP_404_NOT_FOUND])

    def test_cannot_create_event_with_another_users_verification(self):
        self.client.force_authenticate(user=self.pro_user)
        data = self.event_data.copy()
        data["organizer_verification"] = self.other_verification.id
        response = self.client.post("/api/events/create/", data, format="json")
        self.assertIn(response.status_code, [status.HTTP_400_BAD_REQUEST, status.HTTP_404_NOT_FOUND])

    # ------------------------------------------
    # ORGANIZER_VERIFICATION READ-ONLY ON UPDATE
    # ------------------------------------------

    def test_organizer_verification_is_read_only_on_update(self):
        # Create initial event
        event = Event.objects.create(
            organizer_verification=self.approved_verification,
            title="Initial Title",
            description="Initial Description",
            start_date=self.now + timedelta(days=10),
            end_date=self.now + timedelta(days=12),
            registration_deadline=self.now + timedelta(days=5),
            status="upcoming",
        )

        self.client.force_authenticate(user=self.pro_user)

        # Attempt to change organizer_verification to another verification via PATCH
        response = self.client.patch(
            f"/api/events/{event.id}/manage/",
            {
                "title": "Updated Title",
                "organizer_verification": self.other_verification.id,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        event.refresh_from_db()
        self.assertEqual(event.title, "Updated Title")
        # Ensure organizer_verification was NOT changed
        self.assertEqual(event.organizer_verification_id, self.approved_verification.id)

    # ------------------------------------------
    # DATE VALIDATION
    # ------------------------------------------

    def test_reject_end_date_before_start_date_on_create(self):
        self.client.force_authenticate(user=self.pro_user)
        data = self.event_data.copy()
        data["start_date"] = (self.now + timedelta(days=10)).isoformat()
        data["end_date"] = (self.now + timedelta(days=8)).isoformat()  # before start

        response = self.client.post("/api/events/create/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("end_date", response.data)

    def test_reject_registration_deadline_after_start_date_on_create(self):
        self.client.force_authenticate(user=self.pro_user)
        data = self.event_data.copy()
        data["start_date"] = (self.now + timedelta(days=10)).isoformat()
        data["registration_deadline"] = (self.now + timedelta(days=12)).isoformat()  # after start

        response = self.client.post("/api/events/create/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("registration_deadline", response.data)

    def test_date_validation_on_patch_single_field(self):
        event = Event.objects.create(
            organizer_verification=self.approved_verification,
            title="Date Test Event",
            description="Testing PATCH dates",
            start_date=self.now + timedelta(days=10),
            end_date=self.now + timedelta(days=15),
            registration_deadline=self.now + timedelta(days=5),
            status="upcoming",
        )

        self.client.force_authenticate(user=self.pro_user)

        # Send only end_date before the existing start_date
        response = self.client.patch(
            f"/api/events/{event.id}/manage/",
            {"end_date": (self.now + timedelta(days=8)).isoformat()},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("end_date", response.data)

        # Send only registration_deadline after the existing start_date
        response = self.client.patch(
            f"/api/events/{event.id}/manage/",
            {"registration_deadline": (self.now + timedelta(days=12)).isoformat()},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("registration_deadline", response.data)

    # ------------------------------------------
    # LIST & PAGINATION
    # ------------------------------------------

    def test_event_list_is_paginated(self):
        Event.objects.create(
            organizer_verification=self.approved_verification,
            title="Public Event",
            description="Everyone welcome",
            start_date=self.now + timedelta(days=5),
            end_date=self.now + timedelta(days=6),
            status="upcoming",
        )

        response = self.client.get("/api/events/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Check DRF pagination structure
        self.assertIn("results", response.data)
        self.assertIn("count", response.data)
        self.assertGreaterEqual(response.data["count"], 1)

