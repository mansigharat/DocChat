from django.contrib import admin
from api.models import User
from .models import Document

admin.site.register(User)
admin.site.register(Document)