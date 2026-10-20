from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AttendanceCorrectionViewSet,
    AttendanceLineViewSet,
    AttendanceReportView,
    AttendanceSessionViewSet,
)

router = DefaultRouter()
router.register(
    "attendance/sessions", AttendanceSessionViewSet, basename="attendancesession"
)
router.register("attendance/lines", AttendanceLineViewSet, basename="attendanceline")
router.register(
    "attendance/corrections", AttendanceCorrectionViewSet,
    basename="attendancecorrection",
)

urlpatterns = [
    path("attendance/reports/", AttendanceReportView.as_view(), name="attendance-report"),
    path("", include(router.urls)),
]
