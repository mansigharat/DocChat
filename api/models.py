from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    pass


class Document(models.Model):

    class Status(models.TextChoices):
        UPLOADED = 'uploaded', 'Uploaded'
        PROCESSING = 'processing', 'Processing'
        READY = 'ready', 'Ready'
        FAILED = 'failed', 'Failed'

    status = models.CharField(
    max_length=20,
    choices=Status.choices,
    default=Status.UPLOADED
)

    title = models.CharField(max_length=255)

    owner = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    related_name='documents',
)
    file = models.FileField(upload_to='documents/')