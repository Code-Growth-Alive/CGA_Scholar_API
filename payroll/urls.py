from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    PayslipLineViewSet,
    PayslipViewSet,
    SalaryAdvanceViewSet,
    SalaryContractViewSet,
)

router = DefaultRouter()
router.register("salary-contracts", SalaryContractViewSet, basename="salarycontract")
router.register("salary-advances", SalaryAdvanceViewSet, basename="salaryadvance")
router.register("payslips", PayslipViewSet, basename="payslip")
router.register("payslip-lines", PayslipLineViewSet, basename="payslipline")

urlpatterns = [
    path("", include(router.urls)),
]
