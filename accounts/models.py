from django.db import models
from django.contrib.auth.models import User


class FaceProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    face_image = models.ImageField(
        upload_to='faces/'
    )

    face_embedding = models.JSONField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

class RegistrationAdmin(models.Model):
    username = models.CharField(
        max_length=100,
        unique=True
    )

    email = models.EmailField(
        unique=True
    )

    password = models.CharField(
        max_length=255
    )

    is_active = models.BooleanField(
        default=True
    )

    def __str__(self):
        return self.username