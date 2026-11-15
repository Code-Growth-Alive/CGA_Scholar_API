from django.db import transaction as db_transaction
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.views import CreatedByMixin, SchoolScopedViewSetMixin
from core.pdf import html_table, render_pdf
from treasury.models import Transaction

from .models import Payslip, PayslipLine, SalaryAdvance, SalaryContract
from .serializers import (
    PayslipLineSerializer,
    PayslipSerializer,
    SalaryAdvanceSerializer,
    SalaryContractSerializer,
)


class SalaryContractViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant"}
    queryset = SalaryContract.objects.all().select_related("staff")
    serializer_class = SalaryContractSerializer
    filterset_fields = ["school", "staff", "currency", "is_active"]


class SalaryAdvanceViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant"}
    queryset = SalaryAdvance.objects.all().select_related("staff", "transaction")
    serializer_class = SalaryAdvanceSerializer
    filterset_fields = ["staff", "currency", "recovery_plan"]


class PayslipViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant"}
    queryset = Payslip.objects.all().select_related("staff").prefetch_related("lines")
    serializer_class = PayslipSerializer
    filterset_fields = ["staff", "period", "status", "currency"]

    @action(detail=True, methods=["get"], url_path="payslip.pdf")
    def payslip_pdf(self, request, pk=None):
        payslip = self.get_object()
        from saas.models import SchoolSettings
        from treasury.views import _pdf_response

        rows = [
            (line.label, line.get_type_display(), line.amount, payslip.currency)
            for line in payslip.lines.all()
        ]
        body = (
            f"<h1>Fiche de paie {payslip.period}</h1>"
            f"<p><strong>Personnel :</strong> {payslip.staff.get_full_name()}</p>"
            f"<p><strong>Statut :</strong> {payslip.get_status_display()}</p>"
            + html_table(["Libellé", "Type", "Montant", "Devise"], rows)
            + f"<h2>Brut : {payslip.gross} {payslip.currency}</h2>"
            f"<p>Retenues : {payslip.deductions} · Avance récupérée : "
            f"{payslip.advance_recovered}</p>"
            f"<h2>Net : {payslip.net} {payslip.currency}</h2>"
        )
        school_settings, _ = SchoolSettings.objects.get_or_create(
            school=payslip.school
        )
        pdf = render_pdf(
            title=f"Fiche de paie {payslip.period}",
            body_html=body,
            school=payslip.school,
            school_settings=school_settings,
        )
        return _pdf_response(pdf, f"fiche-paie-{payslip.period}-{payslip.pk}.pdf")

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        """POST /payslips/{id}/approve/ — Brouillon -> Approuvé (Directeur)."""
        payslip = self.get_object()
        if payslip.status != Payslip.Status.DRAFT:
            return Response(
                {"detail": "Seules les fiches de paie en brouillon peuvent être approuvées."},
                status=status.HTTP_409_CONFLICT,
            )
        payslip.status = Payslip.Status.APPROVED
        payslip.save(update_fields=["status"])
        return Response(PayslipSerializer(payslip).data)

    @action(detail=True, methods=["post"])
    def pay(self, request, pk=None):
        """POST /payslips/{id}/pay/ — Approuvé -> Payé, enregistre un paiement de salaire."""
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

        cash_box = CashBox.objects.get(pk=cash_box_id)
        with db_transaction.atomic():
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
                status=Transaction.Status.POSTED,
                posted_at=timezone.now(),
            )
            payslip.status = Payslip.Status.PAID
            payslip.transaction = trx
            payslip.number = number
            payslip.save(update_fields=["status", "transaction", "number"])
        return Response(PayslipSerializer(payslip).data)


class PayslipLineViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant"}
    school_lookup = "payslip__school"
    queryset = PayslipLine.objects.all().select_related("payslip")
    serializer_class = PayslipLineSerializer
    filterset_fields = ["payslip", "type"]
