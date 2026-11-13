
from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from api.models import Project, ProjectApplication, Notification


User = get_user_model()


class ProjectApplicationNotificationTests(APITestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="projectowner",
            email="owner@example.com",
            password="TestPass123!",
        )

        self.applicant = User.objects.create_user(
            username="student",
            email="student@example.com",
            password="TestPass123!",
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            email="other@example.com",
            password="TestPass123!",
        )

        self.project = Project.objects.create(
            owner=self.owner,
            project_name="ROVEX Test Project",
            short_description="A test project",
            project_bio="Testing project application notifications.",
            tech_stack=["Python", "Django"],
            members_needed=2,
            status="recruiting",
        )

    def test_applying_creates_notification_for_project_owner(self):
        self.client.force_authenticate(user=self.applicant)

        response = self.client.post(
            "/api/projects/apply/",
            {
                "project": self.project.id,
                "role": "Backend Developer",
                "message": "I would like to contribute.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertTrue(
            Notification.objects.filter(
                recipient=self.owner,
                actor=self.applicant,
                notification_type="project_application",
            ).exists()
        )

        self.assertFalse(
            Notification.objects.filter(
                recipient=self.applicant,
                notification_type="project_application",
            ).exists()
        )

    def test_accepting_application_notifies_applicant(self):
        application = ProjectApplication.objects.create(
            project=self.project,
            applicant=self.applicant,
            role="Backend Developer",
            message="I would like to contribute.",
        )

        self.client.force_authenticate(user=self.owner)

        response = self.client.patch(
            f"/api/applications/{application.id}/status/",
            {"status": "accepted"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertTrue(
            Notification.objects.filter(
                recipient=self.applicant,
                actor=self.owner,
                notification_type="application_update",
                title="Application Accepted!",
            ).exists()
        )

    def test_rejecting_application_notifies_applicant(self):
        application = ProjectApplication.objects.create(
            project=self.project,
            applicant=self.applicant,
            role="Backend Developer",
            message="I would like to contribute.",
        )

        self.client.force_authenticate(user=self.owner)

        response = self.client.patch(
            f"/api/applications/{application.id}/status/",
            {"status": "rejected"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertTrue(
            Notification.objects.filter(
                recipient=self.applicant,
                actor=self.owner,
                notification_type="application_update",
                title="Application Update",
            ).exists()
        )

    def test_user_cannot_view_another_users_notifications(self):
        notification = Notification.objects.create(
            recipient=self.owner,
            actor=self.applicant,
            notification_type="project_application",
            title="New Project Application",
            message="A student applied to your project.",
        )

        self.client.force_authenticate(user=self.other_user)

        response = self.client.patch(
            f"/api/notifications/{notification.id}/",
            {},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        self.assertFalse(
            Notification.objects.get(id=notification.id).is_read
        )
