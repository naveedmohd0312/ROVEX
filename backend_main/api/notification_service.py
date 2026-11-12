from django.utils import timezone

from .models import Notification


def create_notification(
    recipient,
    notification_type,
    title,
    message,
    actor=None,
    target_url="",
):
    """
    Create a notification for a user.
    """

    if not recipient or not recipient.is_active:
        return None

    if actor and recipient.pk == actor.pk:
        return None
        
    return Notification.objects.create(
        recipient=recipient,
        actor=actor,
        notification_type=notification_type,
        title=title,
        message=message,
        target_url=target_url,
    )


def mark_notification_as_read(notification):
    """
    Mark a notification as read.
    """

    if not notification.is_read:
        notification.is_read = True
        notification.read_at = timezone.now()

        notification.save(
            update_fields=["is_read", "read_at"]
        )

    return notification