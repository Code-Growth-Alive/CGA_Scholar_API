from django.db.models import F, Q, Sum
from django.http import HttpResponse
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.views import CreatedByMixin, RolePermission, SchoolScopedViewSetMixin
from core.pdf import html_table, render_pdf, request_school
from saas.models import SchoolSettings

from .models import FeeItem, FeeScale, Installment, StudentDebt
from .serializers import (
    FeeItemSerializer,
    FeeScaleSerializer,
    InstallmentSerializer,
    StudentDebtSerializer,
)


class FeeItemViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant", "cashier"}
    queryset = FeeItem.objects.all()
    serializer_class = FeeItemSerializer
    filterset_fields = ["school", "direction", "is_active"]
    search_fields = ["label"]


class FeeScaleViewSet(SchoolScopedViewSetMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant", "cashier"}
    school_lookup = "school_year__school"
    queryset = FeeScale.objects.all().select_related(
        "fee_item", "school_class", "school_year"
    )
    serializer_class = FeeScaleSerializer
    filterset_fields = ["fee_item", "school_class", "school_year", "currency"]


class InstallmentViewSet(SchoolScopedViewSetMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant", "cashier"}
    school_lookup = "fee_scale__school_year__school"
    queryset = Installment.objects.all().select_related("fee_scale")
    serializer_class = InstallmentSerializer
    filterset_fields = ["fee_scale", "rank"]


class StudentDebtViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant", "cashier"}
    school_lookup = "school_year__school"
    queryset = StudentDebt.objects.all().select_related(
        "student", "fee_item", "school_year"
    )
    serializer_class = StudentDebtSerializer
    filterset_fields = ["student", "fee_item", "school_year", "currency"]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.query_params.get("outstanding", "").lower() in {"1", "true", "yes"}:
            queryset = queryset.annotate(
                net_due_value=F("amount_due") - F("discount_amount"),
                paid_total=Sum(
                    "student__transactions__amount",
                    filter=Q(
                        student__transactions__type="STUDENT_PAYMENT",
                        student__transactions__status="POSTED",
                        student__transactions__currency=F("currency"),
                        student__transactions__fee_item=F("fee_item"),
                        student__transactions__date__gte=F("school_year__start_date"),
                        student__transactions__date__lte=F("school_year__end_date"),
                    ),
                )
            ).filter(net_due_value__gt=F("paid_total"))
        return queryset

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


class SolvencyReportPdfView(viewsets.ViewSet):
    """GET /reports/solvency.pdf/ — état des impayés en PDF."""

    permission_classes = [permissions.IsAuthenticated, RolePermission]
    allowed_roles = {"promoter", "director", "accountant", "cashier"}

    def list(self, request):
        school = request_school(request)
        if school is None:
            return Response(
                {"detail": "Aucun établissement associé à ce compte."},
                status=status.HTTP_403_FORBIDDEN,
            )
        queryset = StudentDebt.objects.filter(
            school_year__school=school
        ).select_related("student", "fee_item", "school_year")
        for parameter, field in (
            ("student", "student_id"),
            ("school_year", "school_year_id"),
            ("fee_item", "fee_item_id"),
            ("currency", "currency"),
        ):
            if request.query_params.get(parameter):
                queryset = queryset.filter(
                    **{field: request.query_params[parameter]}
                )
        if request.query_params.get("outstanding", "true").lower() in {
            "1", "true", "yes",
        }:
            queryset = [
                debt for debt in queryset if debt.remaining > 0
            ]
        rows = [
            (
                debt.student.matricule,
                debt.student.get_full_name(),
                debt.school_year.name,
                debt.fee_item.label,
                debt.remaining,
                debt.currency,
                debt.solvency_status,
            )
            for debt in queryset
        ]
        body = (
            "<h1>État de solvabilité</h1>"
            + html_table(
                ["Matricule", "Élève", "Année", "Rubrique", "Reste", "Devise", "Statut"],
                rows,
            )
        )
        school_settings, _ = SchoolSettings.objects.get_or_create(school=school)
        from treasury.views import _pdf_response

        pdf = render_pdf(
            title="État de solvabilité",
            body_html=body,
            school=school,
            school_settings=school_settings,
        )
        return _pdf_response(pdf, "rapport-solvabilite.pdf")
