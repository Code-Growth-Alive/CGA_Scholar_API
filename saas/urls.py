from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ActiveSchoolView,
    ActiveSchoolYearView,
    AppInfoView,
    PermissionCatalogView,
    RoleDefinitionViewSet,
    ChangePasswordView,
    FeatureViewSet,
    ForgotPasswordView,
    LoginView,
    MeView,
    LogoutView,
    PlanViewSet,
    PlatformOverviewView,
    PlatformOwnerListView,
    PlatformPlanCreateView,
    PlatformPromoterCreateView,
    PlatformSchoolOwnerView,
    PlatformSchoolToggleView,
    PlatformUserListView,
    PublicPlanListView,
    PublicSchoolListView,
    RefreshView,
    RegisterView,
    ResetPasswordView,
    SchoolMembershipViewSet,
    SchoolRoleViewSet,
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
router.register("roles", RoleDefinitionViewSet, basename="role")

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
    path("me/active-school/", ActiveSchoolView.as_view(), name="me-active-school"),
    path(
        "me/active-school-year/",
        ActiveSchoolYearView.as_view(),
        name="me-active-school-year",
    ),
    path("permissions/", PermissionCatalogView.as_view(), name="permission-catalog"),
    path("public/app-info/", AppInfoView.as_view(), name="public-app-info"),
    path("public/plans/", PublicPlanListView.as_view(), name="public-plan-list"),
    path("public/schools/", PublicSchoolListView.as_view(), name="public-school-list"),
    path("platform/overview/", PlatformOverviewView.as_view(), name="platform-overview"),
    path("platform/owners/", PlatformOwnerListView.as_view(), name="platform-owner-list"),
    path("platform/users/", PlatformUserListView.as_view(), name="platform-user-list"),
    path("platform/plans/", PlatformPlanCreateView.as_view(), name="platform-plan-create"),
    path(
        "platform/schools/<int:pk>/activate/",
        PlatformSchoolToggleView.as_view(action_name="activate"),
        name="platform-school-activate",
    ),
    path(
        "platform/schools/<int:pk>/deactivate/",
        PlatformSchoolToggleView.as_view(action_name="deactivate"),
        name="platform-school-deactivate",
    ),
    path(
        "platform/schools/<int:pk>/owner/",
        PlatformSchoolOwnerView.as_view(),
        name="platform-school-owner",
    ),
    path(
        "platform/schools/<int:pk>/promoter/",
        PlatformPromoterCreateView.as_view(),
        name="platform-school-promoter",
    ),
    path(
        "schools/<int:school_pk>/memberships/",
        SchoolMembershipViewSet.as_view({"get": "list", "post": "create"}),
        name="school-membership-list",
    ),
    path(
        "schools/<int:school_pk>/memberships/<int:pk>/",
        SchoolMembershipViewSet.as_view(
            {"get": "retrieve", "patch": "partial_update", "delete": "destroy"}
        ),
        name="school-membership-detail",
    ),
    path(
        "schools/<int:school_pk>/roles/",
        SchoolRoleViewSet.as_view({"get": "list", "post": "create"}),
        name="school-role-list",
    ),
    path(
        "schools/<int:school_pk>/roles/<slug:code>/",
        SchoolRoleViewSet.as_view(
            {"get": "retrieve", "patch": "partial_update", "delete": "destroy"}
        ),
        name="school-role-detail",
    ),
    path(
        "schools/<int:school_pk>/roles/<slug:code>/reset/",
        SchoolRoleViewSet.as_view({"post": "reset"}),
        name="school-role-reset",
    ),
    path("", include(router.urls)),
]
