from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from api.models import Notification

User = get_user_model()


class NotificationTests(APITestCase):

    def setUp(self):
        self.password = "RovexPass123!"

        self.user_a = User.objects.create_user(
            username="notif_user_a",
            email="user_a@example.com",
            password=self.password,
            account_type="student",
            email_verified=True,
        )

        self.user_b = User.objects.create_user(
            username="notif_user_b",
            email="user_b@example.com",
            password=self.password,
            account_type="student",
            email_verified=True,
        )

        self.notif_a = Notification.objects.create(
            recipient=self.user_a,
            actor=self.user_b,
            notification_type="project_application",
            title="Application Received",
            message="User B applied to your project.",
            is_read=False,
        )

        self.notif_b = Notification.objects.create(
            recipient=self.user_b,
            actor=self.user_a,
            notification_type="application_update",
            title="Application Accepted",
            message="User A accepted your application.",
            is_read=False,
        )

    def test_list_notifications_only_returns_recipients_notifications(self):
        self.client.force_authenticate(user=self.user_a)
        response = self.client.get("/api/notifications/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Handle both paginated or list format
        results = response.data if isinstance(response.data, list) else response.data.get("results", [])
        ids = [n["id"] for n in results]
        self.assertIn(self.notif_a.id, ids)
        self.assertNotIn(self.notif_b.id, ids)

    def test_unread_count(self):
        self.client.force_authenticate(user=self.user_a)
        response = self.client.get("/api/notifications/unread-count/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["unread_count"], 1)

    def test_mark_notification_as_read(self):
        self.client.force_authenticate(user=self.user_a)
        response = self.client.patch(f"/api/notifications/{self.notif_a.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.notif_a.refresh_from_db()
        self.assertTrue(self.notif_a.is_read)

    def test_cannot_mark_another_users_notification(self):
        self.client.force_authenticate(user=self.user_a)
        response = self.client.patch(f"/api/notifications/{self.notif_b.id}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


    def test_list_notifications_limited_to_latest_50(self):
        # Create 60 notifications for user_a
        Notification.objects.filter(recipient=self.user_a).delete()
        for i in range(60):
            Notification.objects.create(
                recipient=self.user_a,
                actor=self.user_b,
                notification_type="project_application",
                title=f"Notification #{i}",
                message=f"Message #{i}",
            )

        self.client.force_authenticate(user=self.user_a)
        response = self.client.get("/api/notifications/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertEqual(len(response.data), 50)
        # Verify newest is first
        self.assertEqual(response.data[0]["title"], "Notification #59")
