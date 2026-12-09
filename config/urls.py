"""
docchat
1234
"""
from django.urls import path
from api import views
from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path(
        'api/documents/',
        views.DocumentListView.as_view(),
        name='documentlistview'
    ),
    path(
    'api/documents/<int:pk>/',
    views.DocumentDetailView.as_view(),
    name='documentdetailview'
),
path(
    'api/token/',
    TokenObtainPairView.as_view(),
    name='token_obtain_pair'
),

path(
    'api/token/refresh/',
    TokenRefreshView.as_view(),
    name='token_refresh'
),
    path(
        'register/',
        views.RegistrationView.as_view(),
        name="registerview"
    )
]