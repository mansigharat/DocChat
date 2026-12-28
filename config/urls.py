"""
docchat
1234
"""
from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)
from api import views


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
        'api/documents/<int:pk>/summarize/',
        views.SummarizeDocumentView.as_view(),
        name='summarize-document'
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
        name='registerview'
    ),

    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path(
        'api/docs/',
        SpectacularSwaggerView.as_view(url_name='schema'),
        name='swagger-ui'
    ),

    path(
    'api/documents/<int:pk>/ask/',
    views.AskDocumentView.as_view(),
    name='ask-document'
    ),
    
    path(
        'api/worker-status/', 
        views.WorkerStatusView.as_view(), 
        name='worker-status'
    ),
]
