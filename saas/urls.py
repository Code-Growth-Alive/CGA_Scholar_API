from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    FeatureViewSet,
    LoginView,
    MeView,
    LogoutView,
    PlanViewSet,
    RefreshView,
    SchoolSettingsViewSet,
    SchoolViewSet,
    SchoolYearViewSet,
    SubscriptionViewSet,
    UserViewSet,
)

router = DefaultRouter()
router.register("users", UserViewSet, basename="user")
router.register("plans", PlanViewSet, basename="plan")
router.register("features", FeatureViewSet, basename="feature")
router.register("schools", SchoolViewSet, basename="school")
router.register("school-years", SchoolYearViewSet, basename="schoolyear")
router.register("subscriptions", SubscriptionViewSet, basename="subscription")
router.register("settings", SchoolSettingsViewSet, basename="schoolsettings")

urlpatterns = [
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/refresh/", RefreshView.as_view(), name="refresh"),
    path("auth/logout/", LogoutView.as_view(), name="logout"),
    path("me/", MeView.as_view(), name="me"),
    path("", include(router.urls)),
]
