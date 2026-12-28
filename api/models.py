from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from pgvector.django import VectorField

class User(AbstractUser):
    pass


class Document(models.Model):

    class Status(models.TextChoices):
        UPLOADED = 'uploaded', 'Uploaded'
        PROCESSING = 'processing', 'Processing'
        READY = 'ready', 'Ready'
        FAILED = 'failed', 'Failed'

    class SummaryStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'

    title = models.CharField(max_length=255)

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='documents'
    )

    file = models.FileField(upload_to='documents/')

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.UPLOADED
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    extracted_text = models.TextField(blank=True, default='')

    summary = models.JSONField(default=dict, blank=True)

    summary_status = models.CharField(
        max_length=20,
        choices=SummaryStatus.choices,
        default=SummaryStatus.PENDING
    )

    summary_error = models.TextField(blank=True, null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['owner', 'title'],
                name='unique_document_per_owner'
            ),
            models.CheckConstraint(
                condition=models.Q(
                    status__in=[
                        'uploaded',
                        'processing',
                        'ready',
                        'failed'
                    ]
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

class Chunk(models.Model):

    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name='chunks'
    )

    content = models.TextField()
    chunk_index = models.PositiveIntegerField()
    embedding = VectorField(dimensions=384)
    created_at = models.DateTimeField(auto_now_add=True)
    page_number = models.PositiveIntegerField(
    null=True,
    blank=True
)
    class Meta:
        ordering = ['chunk_index']

        constraints = [
            models.UniqueConstraint(
                fields=['document', 'chunk_index'],
                name='unique_chunk_per_document'
            )
        ]

    def __str__(self):
        return f"Chunk {self.chunk_index} - Document {self.document_id}"

class WorkerHeartbeat(models.Model):
    last_seen = models.DateTimeField()