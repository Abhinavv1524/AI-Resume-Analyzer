from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    AuthViewSet,
    ProfileViewSet,
    ResumeViewSet,
    AnalyzeViewSet,
    HealthCheckView,
)

router = DefaultRouter()
router.register(r"auth", AuthViewSet, basename="auth")
router.register(r"profile", ProfileViewSet, basename="profile")
router.register(r"resumes", ResumeViewSet, basename="resumes")
router.register(r"analyze", AnalyzeViewSet, basename="analyze")

urlpatterns = [
    path("", include(router.urls)),
    path("health/", HealthCheckView.as_view(), name="health-check"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
]
