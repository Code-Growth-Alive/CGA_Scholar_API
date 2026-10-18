from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.views import CreatedByMixin

from .models import FeeItem, FeeScale, Installment, StudentDebt
from .serializers import (
    FeeItemSerializer,
    FeeScaleSerializer,
    InstallmentSerializer,
    StudentDebtSerializer,
)


class FeeItemViewSet(CreatedByMixin, viewsets.ModelViewSet):
    queryset = FeeItem.objects.all()
    serializer_class = FeeItemSerializer
    filterset_fields = ["school", "direction", "is_active"]
    search_fields = ["label"]


class FeeScaleViewSet(viewsets.ModelViewSet):
    queryset = FeeScale.objects.all().select_related(
        "fee_item", "school_class", "school_year"
    )
    serializer_class = FeeScaleSerializer
    filterset_fields = ["fee_item", "school_class", "school_year", "currency"]


class InstallmentViewSet(viewsets.ModelViewSet):
    queryset = Installment.objects.all().select_related("fee_scale")
    serializer_class = InstallmentSerializer
    filterset_fields = ["fee_scale", "rank"]


class StudentDebtViewSet(CreatedByMixin, viewsets.ModelViewSet):
    queryset = StudentDebt.objects.all().select_related(
        "student", "fee_item", "school_year"
    )
    serializer_class = StudentDebtSerializer
    filterset_fields = ["student", "fee_item", "school_year", "currency"]

    @action(detail=True, methods=["post"])
    def discount(self, request, pk=None):
        """POST /debts/{id}/discount/ — applique une remise approuvée par le Directeur."""
        debt = self.get_object()
        amount = request.data.get("discount_amount")
        reason = request.data.get("discount_reason")
        if not reason:
            return Response(
                {"discount_reason": ["Un motif est requis."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if amount is not None:
            from decimal import Decimal, InvalidOperation

            try:
                debt.discount_amount = Decimal(str(amount))
            except InvalidOperation:
                return Response(
                    {"discount_amount": ["Montant invalide."]},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        debt.discount_reason = reason
        debt.discount_approved_by = request.user
        debt.save()
        return Response(StudentDebtSerializer(debt).data)
