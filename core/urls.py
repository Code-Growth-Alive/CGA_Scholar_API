from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .dashboard import (
    SuperAdminActivityView,
    SuperAdminDashboardView,
    SuperAdminSchoolsView,
    SuperAdminSubscriptionsView,
    SuperAdminUsersView,
)
from .views import ApprovalRequestViewSet, AuditLogViewSet

router = DefaultRouter()
router.register("audit", AuditLogViewSet, basename="auditlog")
router.register("approval-requests", ApprovalRequestViewSet, basename="approvalrequest")

urlpatterns = [
    path(
        "dashboard/super-admin/",
        SuperAdminDashboardView.as_view(),
        name="super-admin-dashboard",
    ),
    path(
        "dashboard/super-admin/overview/",
        SuperAdminDashboardView.as_view(),
        name="super-admin-dashboard-overview",
    ),
    path(
        "dashboard/super-admin/schools/",
        SuperAdminSchoolsView.as_view(),
        name="super-admin-dashboard-schools",
    ),
    path(
        "dashboard/super-admin/users/",
        SuperAdminUsersView.as_view(),
        name="super-admin-dashboard-users",
    ),
    path(
        "dashboard/super-admin/subscriptions/",
        SuperAdminSubscriptionsView.as_view(),
        name="super-admin-dashboard-subscriptions",
    ),
    path(
        "dashboard/super-admin/activity/",
        SuperAdminActivityView.as_view(),
        name="super-admin-dashboard-activity",
    ),
    path("", include(router.urls)),
]
