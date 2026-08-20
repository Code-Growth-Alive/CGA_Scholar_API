from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    CashRegisterViewSet,
    CashRegisterBalanceViewSet,
    FeeScheduleViewSet,
    StudentViewSet,
    StudentClassViewSet,
    StudentPaymentViewSet,
    OtherEntryViewSet,
    ExpenseViewSet,
    DashboardView,
)

app_name = "finance"

router = DefaultRouter()
router.register("cash-registers", CashRegisterViewSet)
router.register("cash-register-balances", CashRegisterBalanceViewSet)
router.register("fee-schedules", FeeScheduleViewSet)
router.register("students", StudentViewSet)
router.register("student-classes", StudentClassViewSet)
router.register("payments", StudentPaymentViewSet)
router.register("entries", OtherEntryViewSet)
router.register("expenses", ExpenseViewSet)
router.register("dashboard", DashboardView, basename="dashboard")

urlpatterns = [
    path("", include(router.urls)),
]
