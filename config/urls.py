from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from apps.chat.views import (
    CustomTokenObtainPairView,
    CustomTokenRefreshView,
)
from apps.chat.views import CustomLogoutView

urlpatterns = [
    path("admin/", admin.site.urls),

    path(
        "api/chat/",
        include("apps.chat.urls")
    ),

    path(
        "api/token/",
        CustomTokenObtainPairView.as_view(),
        name="token_obtain_pair"
    ),

    path(
        "api/token/refresh/",
        CustomTokenRefreshView.as_view(),
        name="token_refresh"
    ),

    path(
        "api/logout/",
        CustomLogoutView.as_view(),
        name="logout"
    ),
]