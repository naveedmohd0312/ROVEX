from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ACCOUNT_TYPES = [
        ("student", "Student"),
        ("professional", "Professional"),
    ]

    account_type = models.CharField(
        max_length=20,
        choices=ACCOUNT_TYPES,
        default="student",
    )

    def __str__(self):
        return self.username