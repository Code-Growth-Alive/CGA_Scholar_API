from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AttachmentViewSet,
    CashBoxViewSet,
    CashClosureViewSet,
    ExchangeRateViewSet,
    ExpenseCategoryViewSet,
    TransactionViewSet,
)

router = DefaultRouter()
router.register("cash-boxes", CashBoxViewSet, basename="cashbox")
router.register("expense-categories", ExpenseCategoryViewSet, basename="expensecategory")
router.register("exchange-rates", ExchangeRateViewSet, basename="exchangerate")
router.register("transactions", TransactionViewSet, basename="transaction")
router.register("attachments", AttachmentViewSet, basename="attachment")
router.register("cash-closures", CashClosureViewSet, basename="cashclosure")

urlpatterns = [
    path("", include(router.urls)),
]
