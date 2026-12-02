from django.db import transaction as db_transaction
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from core.notifications import send_notification
from core.rbac import scoped_cash_box_id
from core.views import CreatedByMixin, SchoolScopedViewSetMixin
from treasury.models import Transaction
from treasury.services import check_cash_available

from .models import Payslip, PayslipLine, SalaryAdvance, SalaryContract
from .serializers import (
    PayslipLineSerializer,
    PayslipSerializer,
    SalaryAdvanceSerializer,
    SalaryContractSerializer,
)


class SalaryContractViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    permission_scope = "payroll"
    queryset = SalaryContract.objects.all().select_related("staff")
    serializer_class = SalaryContractSerializer
    filterset_fields = ["school", "staff", "currency", "is_active"]


class SalaryAdvanceViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    permission_scope = "payroll"
    queryset = SalaryAdvance.objects.all().select_related("staff", "transaction")
    serializer_class = SalaryAdvanceSerializer
    filterset_fields = ["staff", "currency", "recovery_plan"]


class PayslipViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    permission_scope = "payroll"
    action_permissions = {"approve": "approvals.decide", "pay": "finance.disburse"}
    queryset = Payslip.objects.all().select_related("staff").prefetch_related("lines")
    serializer_class = PayslipSerializer
    filterset_fields = ["staff", "period", "status", "currency"]

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        """POST /payslips/{id}/approve/ — Brouillon -> Approuvé (promoteur)."""
        payslip = self.get_object()
        if payslip.status != Payslip.Status.DRAFT:
            return Response(
                {"detail": "Seules les fiches de paie en brouillon peuvent être approuvées."},
                status=status.HTTP_409_CONFLICT,
            )
        payslip.status = Payslip.Status.APPROVED
        payslip.save(update_fields=["status"])
        send_notification(
            "payslip_approved",
            user=payslip.staff,
            school=payslip.school,
            message=(
                f"Votre fiche de paie {payslip.period} d'un montant net de "
                f"{payslip.net} {payslip.currency} a été approuvée."
            ),
        )
        return Response(PayslipSerializer(payslip).data)

    @action(detail=True, methods=["post"])
    def pay(self, request, pk=None):
        """POST /payslips/{id}/pay/ — Approuvé -> Payé, enregistre un paiement de salaire (sortie)."""
        payslip = self.get_object()
        if payslip.status != Payslip.Status.APPROVED:
            return Response(
                {"detail": "Seules les fiches de paie approuvées peuvent être payées."},
                status=status.HTTP_409_CONFLICT,
            )
        cash_box_id = request.data.get("cash_box")
        if not cash_box_id:
            return Response(
                {"cash_box": ["Une caisse est requise."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        from treasury.models import CashBox

        cash_box = CashBox.objects.filter(
            pk=cash_box_id, school_id=payslip.school_id
        ).first()
        if cash_box is None:
            return Response(
                {"cash_box": ["Caisse introuvable dans cet établissement."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        box_scope = scoped_cash_box_id(request)
        if box_scope is not None and cash_box.pk != box_scope:
            raise PermissionDenied("Vous ne pouvez décaisser que sur votre caisse.")
        with db_transaction.atomic():
            check_cash_available(cash_box, payslip.currency, payslip.net)
            number = Transaction.allocate_number(
                cash_box, Transaction.Type.SALARY_PAYMENT
            )
            trx = Transaction.objects.create(
                school=payslip.school,
                created_by=request.user,
                cash_box=cash_box,
                type=Transaction.Type.SALARY_PAYMENT,
                number=number,
                amount=payslip.net,
                currency=payslip.currency,
                reason=f"Fiche de paie {payslip.period} — {payslip.staff}",
                payroll_ref=str(payslip.id),
                allocation_bucket="PERSONNEL",
                status=Transaction.Status.POSTED,
                disbursed_by=request.user,
                disbursed_at=timezone.now(),
                posted_at=timezone.now(),
            )
            payslip.status = Payslip.Status.PAID
            payslip.transaction = trx
            payslip.number = number
            payslip.save(update_fields=["status", "transaction", "number"])
        send_notification(
            "payslip_paid",
            user=payslip.staff,
            school=payslip.school,
            message=(
                f"Votre fiche de paie {payslip.period} d'un montant net de "
                f"{payslip.net} {payslip.currency} a été payée."
            ),
        )
        return Response(PayslipSerializer(payslip).data)


class PayslipLineViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    permission_scope = "payroll"
    school_lookup = "payslip__school"
    queryset = PayslipLine.objects.all().select_related("payslip")
    serializer_class = PayslipLineSerializer
    filterset_fields = ["payslip", "type"]
