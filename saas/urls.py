from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ChangePasswordView,
    FeatureViewSet,
    ForgotPasswordView,
    LoginView,
    MeView,
    LogoutView,
    PlanViewSet,
    RefreshView,
    RegisterView,
    ResetPasswordView,
    SchoolSettingsViewSet,
    SchoolViewSet,
    SchoolYearViewSet,
    SubscriptionViewSet,
    UserViewSet,
    VerifyView,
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
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/signup/", RegisterView.as_view(), name="signup"),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/refresh/", RefreshView.as_view(), name="refresh"),
    path("auth/verify/", VerifyView.as_view(), name="verify"),
    path("auth/logout/", LogoutView.as_view(), name="logout"),
    path("auth/change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("auth/forgot-password/", ForgotPasswordView.as_view(), name="forgot-password"),
    path("auth/reset-password/", ResetPasswordView.as_view(), name="reset-password"),
    path("me/", MeView.as_view(), name="me"),
    path("", include(router.urls)),
]
