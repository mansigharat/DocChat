from django.db import models  
from django.conf import settings
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    pass


class Document(models.Model):

    class Status(models.TextChoices):
# python constant name = database value store , human readable value display label
        UPLOADED = 'uploaded', 'Uploaded'
        PROCESSING = 'processing', 'Processing'
        READY = 'ready', 'Ready'
        FAILED = 'failed', 'Failed'

    status = models.CharField(
    max_length=20,
    choices=Status.choices,
    default=Status.UPLOADED
)

    title = models.CharField(
        max_length=255
    )

    owner = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    related_name='documents',
)
    file = models.FileField(upload_to='documents/')

    created_at = models.DateTimeField(auto_now_add = True) #Automatically records creation time
    updated_at = models.DateTimeField(auto_now = True) #Automatically updates modification time on save

    extracted_text = models.TextField(blank=True, default='')
    summary = models.JSONField(default=dict, blank=True)
    summary_status = models.CharField(max_length=20,default="pending")

    summary_error = models.TextField(blank=True, null=True)


    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['owner', 'title'],
                name='unique_document_per_owner'
            ),
            models.CheckConstraint(
                condition=models.Q(
                    status__in=['uploaded', 'processing', 'ready', 'failed']
                ),
                name='valid_document_status'
            )
        ]

        indexes = [
            models.Index(
                fields=['owner', '-created_at'],
                name='doc_owner_created_idx'
            )
        ]

        