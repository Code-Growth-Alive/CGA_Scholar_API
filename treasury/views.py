from decimal import Decimal

from django.db import transaction as db_transaction
from django.utils import timezone
from django.http import HttpResponse
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.views import CreatedByMixin, SchoolScopedViewSetMixin
from core.pdf import html_table, render_pdf
from saas.models import SchoolSettings

from .models import (
    Attachment,
    CashBox,
    CashClosure,
    ExpenseCategory,
    ExchangeRate,
    Transaction,
)
from .serializers import (
    AttachmentSerializer,
    CashBoxSerializer,
    CashClosureSerializer,
    ExpenseCategorySerializer,
    ExchangeRateSerializer,
    TransactionSerializer,
)


class CashBoxViewSet(SchoolScopedViewSetMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant", "cashier"}
    queryset = CashBox.objects.all().select_related("direction", "cashier")
    serializer_class = CashBoxSerializer
    filterset_fields = ["school", "direction", "is_active"]
    search_fields = ["code", "label"]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.role == "cashier":
            queryset = queryset.filter(
                cashier=self.request.user
            ) | queryset.filter(
                user_memberships__user=self.request.user
            )
        return queryset.distinct()

    @action(detail=True, methods=["get"])
    def journal(self, request, pk=None):
        """GET /cash-boxes/{id}/journal/?from=&to=&type=&currency= - Journal d'une caisse"""
        box = self.get_object()
        qs = box.transactions.all()
        date_from = request.query_params.get("from")
        date_to = request.query_params.get("to")
        tx_type = request.query_params.get("type")
        currency = request.query_params.get("currency")
        if date_from:
            qs = qs.filter(date__gte=date_from)
        if date_to:
            qs = qs.filter(date__lte=date_to)
        if tx_type:
            qs = qs.filter(type=tx_type)
        if currency:
            qs = qs.filter(currency=currency)
        school_year_id = request.query_params.get("school_year")
        if school_year_id:
            from saas.models import SchoolYear
            year = SchoolYear.objects.filter(
                pk=school_year_id, school_id=box.school_id
            ).first()
            if year:
                qs = qs.filter(date__range=(year.start_date, year.end_date))
        return Response(TransactionSerializer(qs, many=True).data)

    @action(detail=True, methods=["get"], url_path="balance-sheet.pdf")
    def balance_sheet_pdf(self, request, pk=None):
        box = self.get_object()
        qs = box.transactions.filter(status=Transaction.Status.POSTED)
        if request.query_params.get("from"):
            qs = qs.filter(date__gte=request.query_params["from"])
        if request.query_params.get("to"):
            qs = qs.filter(date__lte=request.query_params["to"])
        usd_balance = sum(
            (tx.signed_amount for tx in qs if tx.currency == "USD"),
            Decimal("0.00"),
        )
        cdf_balance = sum(
            (tx.signed_amount for tx in qs if tx.currency == "CDF"),
            Decimal("0.00"),
        )
        rows = [
            (
                tx.date,
                tx.number,
                tx.get_type_display(),
                f"{tx.signed_amount} {tx.currency}",
            )
            for tx in qs.order_by("date", "id")
        ]
        body = (
            f"<h1>État de caisse — {box.label}</h1>"
            f"<p>Solde USD : <strong>{usd_balance}</strong> · "
            f"Solde CDF : <strong>{cdf_balance}</strong></p>"
            + html_table(["Date", "Numéro", "Type", "Montant"], rows)
        )
        school_settings, _ = SchoolSettings.objects.get_or_create(school=box.school)
        pdf = render_pdf(
            title=f"État de caisse {box.code}",
            body_html=body,
            school=box.school,
            school_settings=school_settings,
        )
        return _pdf_response(pdf, f"etat-caisse-{box.code}.pdf")


class ExpenseCategoryViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant"}
    queryset = ExpenseCategory.objects.all()
    serializer_class = ExpenseCategorySerializer
    filterset_fields = ["school", "direction"]


class ExchangeRateViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant"}
    queryset = ExchangeRate.objects.all()
    serializer_class = ExchangeRateSerializer
    filterset_fields = ["school", "date", "source_currency", "target_currency"]

    def perform_create(self, serializer):
        serializer.save(set_by=self.request.user, created_by=self.request.user)


class TransactionViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant", "cashier"}
    queryset = Transaction.objects.all().select_related(
        "cash_box", "student", "fee_item", "category"
    )
    serializer_class = TransactionSerializer
    filterset_fields = ["cash_box", "type", "status", "currency", "student"]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.role == "cashier":
            queryset = queryset.filter(
                cash_box__cashier=self.request.user
            ) | queryset.filter(
                cash_box__user_memberships__user=self.request.user
            )
        return queryset.distinct()

    def perform_create(self, serializer):
        data = serializer.validated_data
        cash_box = data["cash_box"]
        tx_type = data["type"]
        tx_date = data.get("date", timezone.now().date())
        idempotency_key = data.get("idempotency_key")
        with db_transaction.atomic():
            if idempotency_key:
                existing = Transaction.objects.filter(
                    school_id=cash_box.school_id, idempotency_key=idempotency_key
                ).first()
                if existing:
                    serializer.instance = existing
                    return existing
            number = Transaction.allocate_number(cash_box, tx_type, tx_date)
            serializer.save(
                number=number, created_by=self.request.user,
                posted_at=timezone.now(),
            )
        return serializer.instance

    @action(detail=True, methods=["get"], url_path="receipt.pdf")
    def receipt_pdf(self, request, pk=None):
        tx = self.get_object()
        if tx.type != Transaction.Type.STUDENT_PAYMENT:
            return Response(
                {"detail": "Cette opération n'est pas un paiement élève."},
                status=status.HTTP_409_CONFLICT,
            )
        return _transaction_pdf_response(tx, "Reçu de paiement", "reçu")

    @action(detail=True, methods=["get"], url_path="voucher.pdf")
    def voucher_pdf(self, request, pk=None):
        tx = self.get_object()
        title = "Bon de sortie" if tx.is_outflow else "Bon de recette"
        return _transaction_pdf_response(tx, title, "bon")

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        """POST /transactions/{id}/reject/ — rejette une sortie en attente."""
        tx = self.get_object()
        if tx.status != Transaction.Status.PENDING_APPROVAL:
            return Response(
                {"detail": "Seules les transactions en attente peuvent être rejetées."},
                status=status.HTTP_409_CONFLICT,
            )
        reason = request.data.get("reason")
        if not reason:
            return Response(
                {"reason": ["Un motif est requis."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        tx.status = Transaction.Status.REJECTED
        tx.reason = f"{tx.reason or ''} Rejet: {reason}".strip()
        tx.save(update_fields=["status", "reason", "updated_at"])
        self._audit("reject", tx)
        return Response(TransactionSerializer(tx).data)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        """POST /transactions/{id}/approve/ — En attente d'approbation -> Comptabilisé."""
        tx = self.get_object()
        if tx.status != Transaction.Status.PENDING_APPROVAL:
            return Response(
                {"detail": "Seules les transactions en attente peuvent être approuvées."},
                status=status.HTTP_409_CONFLICT,
            )
        tx.status = Transaction.Status.POSTED
        tx.approved_by = request.user
        tx.posted_at = timezone.now()
        tx.save(update_fields=["status", "approved_by", "posted_at"])
        self._audit("approve", tx)
        return Response(TransactionSerializer(tx).data)

    @action(detail=True, methods=["post"])
    def reverse(self, request, pk=None):
        """POST /transactions/{id}/reverse/ — écriture inverse, avec approbation direction."""
        original = self.get_object()
        reason = request.data.get("reason")
        if not reason:
            return Response(
                {"reason": ["Un motif est requis."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if original.status == Transaction.Status.REVERSED:
            return Response(
                {"detail": "Déjà extournée."},
                status=status.HTTP_409_CONFLICT,
            )
        counter_type = (
            Transaction.Type.EXPENSE
            if original.type in Transaction.INFLOW_TYPES
            else Transaction.Type.OTHER_INCOME
        )
        with db_transaction.atomic():
            number = Transaction.allocate_number(
                original.cash_box, counter_type, original.date
            )
            reversal = Transaction.objects.create(
                school=original.school,
                created_by=request.user,
                cash_box=original.cash_box,
                type=counter_type,
                number=number,
                date=original.date,
                amount=original.amount,
                currency=original.currency,
                method=original.method,
                reason=reason,
                student=original.student,
                status=Transaction.Status.POSTED,
                reversal_of=original,
                approved_by=request.user,
                posted_at=timezone.now(),
            )
            original.status = Transaction.Status.REVERSED
            original.save(update_fields=["status"])
        self._audit("reverse", reversal)
        return Response(TransactionSerializer(reversal).data)


class AttachmentViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant", "cashier"}
    school_lookup = "transaction__school"
    queryset = Attachment.objects.all()
    serializer_class = AttachmentSerializer
    filterset_fields = ["transaction"]


class CashClosureViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant", "cashier"}
    queryset = CashClosure.objects.all().select_related("cash_box")
    serializer_class = CashClosureSerializer
    filterset_fields = ["cash_box", "date", "currency"]


def _pdf_response(content, filename):
    response = HttpResponse(content, content_type="application/pdf")
    response["Content-Disposition"] = f'inline; filename="{filename}"'
    return response


def _transaction_pdf_response(transaction, title, document_kind):
    school_settings, _ = SchoolSettings.objects.get_or_create(school=transaction.school)
    student = transaction.student
    counterparty = (
        f"{student.get_full_name()} ({student.matricule})"
        if student else transaction.counterparty or "—"
    )
    body = (
        f"<h1>{title}</h1>"
        f"<p><strong>N° :</strong> {transaction.number}</p>"
        f"<p><strong>Date :</strong> {transaction.date}</p>"
        f"<p><strong>Bénéficiaire / payeur :</strong> {counterparty}</p>"
        f"<p><strong>Caisse :</strong> {transaction.cash_box.label}</p>"
        f"<p><strong>Motif :</strong> {transaction.reason or '—'}</p>"
        f"<h2>Montant : {transaction.amount} {transaction.currency}</h2>"
        f"<p>Mode : {transaction.get_method_display()}</p>"
        f"<p>Document : {document_kind.upper()}</p>"
    )
    pdf = render_pdf(
        title=title,
        body_html=body,
        school=transaction.school,
        school_settings=school_settings,
    )
    return _pdf_response(pdf, f"{document_kind}-{transaction.number}.pdf")
