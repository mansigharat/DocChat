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

    # Document APIs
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

    # Authentication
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

    # API Documentation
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
]


# {
#     "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoicmVmcmVzaCIsImV4cCI6MTc5ODAxMjk0NSwiaWF0IjoxNzk3OTI2NTQ1LCJqdGkiOiJkYzkwMjg0NTMzYmQ0MTZmOGIwZmExZWJmMzgxYTNjOSIsInVzZXJfaWQiOiIxIn0.K82QNptKN2pyGWRtWnEOu0wCAiysUrXxiZto2qxx4Nw",
#     "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzk3OTI2ODQ1LCJpYXQiOjE3OTc5MjY1NDUsImp0aSI6IjFjYzA0NGY5NTg4MjQ5MzliOGE1YTAwMTM0YWY1YmIxIiwidXNlcl9pZCI6IjEifQ.zOkSlSJCcp__u2mgn6wQAtIviR5VoDnTLLz_R4P3maI"
# }
# access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzk3OTI3MDY0LCJpYXQiOjE3OTc5MjY3NjQsImp0aSI6ImQ5NGJmYjVkYzkzNTQ1YWRhOWVkZDU2NDgzYmRjNzgyIiwidXNlcl9pZCI6IjEifQ.IxCyGncbmaw8fVO6IJ2v9EKawBKE6YeObZn-BQvTqd0"
# }