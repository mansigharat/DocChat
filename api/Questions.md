# what is abstract class why it used? difference between abstract class and user

When you write class User(AbstractUser), your custom User model inherits all the existing Django authentication fields and functionality.

Without inheritance, User is just a normal Python class, not a Django model.

Forward: "I have a document. Who owns it?" → document.owner

Reverse: "I'm a user. Show me all my documents." → user.documents.all()


from django.db import models  	Provides Django model fields such as CharField, ForeignKey, FileField 
from django.conf import settings  Gives access to your Django project settings
from django.contrib.auth.models import AbstractUser  Provides Django's built-in user functionality for our custom User model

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