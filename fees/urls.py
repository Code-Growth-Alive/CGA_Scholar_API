from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    FeeItemViewSet,
    FeeScaleViewSet,
    InstallmentViewSet,
    SolvencyReportPdfView,
    StudentDebtViewSet,
)

router = DefaultRouter()
router.register("fee-items", FeeItemViewSet, basename="feeitem")
router.register("fee-scales", FeeScaleViewSet, basename="feescale")
router.register("installments", InstallmentViewSet, basename="installment")
router.register("debts", StudentDebtViewSet, basename="studentdebt")

urlpatterns = [
    path(
        "reports/solvency.pdf/",
        SolvencyReportPdfView.as_view({"get": "list"}),
        name="solvency-report-pdf",
    ),
    path("", include(router.urls)),
]
