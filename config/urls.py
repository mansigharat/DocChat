"""
docchat
1234
"""
from api import views
from django.contrib import admin
from django.urls import path

urlpatterns = [
    path('admin/', admin.site.urls),
    path(
        'api/documents/',
        views.DocumentListView.as_view(),
        name='documentlistview'
    ),
]