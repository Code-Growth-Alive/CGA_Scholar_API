from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    TeacherViewSet,
    TeacherAssignmentViewSet,
    AttendanceSessionViewSet,
    TeacherAttendanceViewSet,
    PresenceReportViewSet,
)

app_name = "presences"

router = DefaultRouter()
router.register("teachers", TeacherViewSet)
router.register("assignments", TeacherAssignmentViewSet)
router.register("sessions", AttendanceSessionViewSet)
router.register("attendances", TeacherAttendanceViewSet)
router.register("reports", PresenceReportViewSet, basename="reports")

urlpatterns = [
    path("", include(router.urls)),
]
