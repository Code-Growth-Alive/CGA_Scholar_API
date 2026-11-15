from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AttendanceCorrectionViewSet,
    AttendanceLineViewSet,
    AttendanceReportView,
    AttendanceReportPdfView,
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
    path(
        "attendance/reports.pdf/",
        AttendanceReportPdfView.as_view(),
        name="attendance-report-pdf",
    ),
    path("", include(router.urls)),
]
