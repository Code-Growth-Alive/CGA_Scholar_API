from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AllocationRuleViewSet,
    AllocationViewSet,
    AttachmentViewSet,
    CashBoxViewSet,
    CashClosureViewSet,
    ExchangeRateViewSet,
    ExpenseCategoryViewSet,
    RevenueAllocationReportView,
    TransactionViewSet,
)

router = DefaultRouter()
router.register("cash-boxes", CashBoxViewSet, basename="cashbox")
router.register("expense-categories", ExpenseCategoryViewSet, basename="expensecategory")
router.register("exchange-rates", ExchangeRateViewSet, basename="exchangerate")
router.register("transactions", TransactionViewSet, basename="transaction")
router.register("attachments", AttachmentViewSet, basename="attachment")
router.register("cash-closures", CashClosureViewSet, basename="cashclosure")
router.register("allocation-rules", AllocationRuleViewSet, basename="allocationrule")
router.register("allocations", AllocationViewSet, basename="allocation")

urlpatterns = [
    path("", include(router.urls)),
    path(
        "finance/revenue-allocation/",
        RevenueAllocationReportView.as_view(),
        name="revenue-allocation-report",
    ),
]
