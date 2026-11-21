from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AssignmentViewSet,
    CashierClassViewSet,
    CashierStudentViewSet,
    ClassViewSet,
    DirectionViewSet,
    StaffViewSet,
    StudentClassHistoryViewSet,
    StudentViewSet,
)

router = DefaultRouter()
router.register("directions", DirectionViewSet, basename="direction")
router.register("classes", ClassViewSet, basename="class")
router.register("staff", StaffViewSet, basename="staff")
router.register("students", StudentViewSet, basename="student")
router.register(
    "student-class-histories", StudentClassHistoryViewSet,
    basename="studentclasshistory",
)
router.register("assignments", AssignmentViewSet, basename="assignment")
router.register(
    "cashier/students", CashierStudentViewSet, basename="cashierstudent"
)
router.register("cashier/classes", CashierClassViewSet, basename="cashierclass")

urlpatterns = [
    path("", include(router.urls)),
]
