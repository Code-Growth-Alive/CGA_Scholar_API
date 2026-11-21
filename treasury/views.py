from django.db import transaction as db_transaction
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from core.notifications import send_notification
from core.views import (
    CreatedByMixin,
    RolePermission,
    SchoolScopedViewSetMixin,
    accessible_school_ids,
)
from saas.models import School

from .models import (
    Allocation,
    AllocationRule,
    Attachment,
    CashBox,
    CashClosure,
    ExpenseCategory,
    ExchangeRate,
    Transaction,
)
from .services import allocate_transaction, reverse_allocations, revenue_allocation_report
from .serializers import (
    AllocationRuleSerializer,
    AllocationSerializer,
    AttachmentSerializer,
    CashBoxSerializer,
    CashClosureSerializer,
    ExpenseCategorySerializer,
    ExchangeRateSerializer,
    TransactionSerializer,
)


class CashierWriteRestriction(permissions.BasePermission):
    message = "Cette opération est réservée à la comptabilité et à la direction."

    def has_permission(self, request, view):
        if getattr(request.user, "role", None) != "cashier":
            return True
        if request.method in permissions.SAFE_METHODS:
            return True
        return (
            view.__class__.__name__ == "TransactionViewSet"
            and getattr(view, "action", None) == "create"
        )


class CashBoxViewSet(SchoolScopedViewSetMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant", "cashier"}
    queryset = CashBox.objects.all().select_related("direction", "cashier")
    serializer_class = CashBoxSerializer
    filterset_fields = ["school", "direction", "is_active"]
    search_fields = ["code", "label"]

    def get_permissions(self):
        return [*super().get_permissions(), CashierWriteRestriction()]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.role == "cashier":
            queryset = queryset.filter(
                cashier=self.request.user
            ) | queryset.filter(
                user_memberships__user=self.request.user
            )
            school_ids = self._accessible_school_ids()
            if school_ids is not None:
                queryset = queryset.filter(school_id__in=school_ids)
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
    filterset_fields = ["cash_box", "type", "status", "currency", "student", "allocation_bucket"]

    def get_permissions(self):
        return [*super().get_permissions(), CashierWriteRestriction()]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.role == "cashier":
            queryset = queryset.filter(
                cash_box__cashier=self.request.user
            ) | queryset.filter(
                cash_box__user_memberships__user=self.request.user
            )
            school_ids = self._accessible_school_ids()
            if school_ids is not None:
                queryset = queryset.filter(school_id__in=school_ids)
        return queryset.distinct()

    def create(self, request, *args, **kwargs):
        key = request.data.get("idempotency_key") or request.headers.get("Idempotency-Key")
        if key:
            school_id = request.data.get("school")
            if not school_id:
                school_ids = self._accessible_school_ids()
                if school_ids and len(school_ids) == 1:
                    school_id = next(iter(school_ids))
            existing = Transaction.objects.filter(
                school_id=school_id, idempotency_key=str(key)[:100]
            ).first()
            if existing and self.get_queryset().filter(pk=existing.pk).exists():
                return Response(
                    TransactionSerializer(existing).data,
                    status=status.HTTP_201_CREATED,
                )
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        data = serializer.validated_data
        cash_box = data["cash_box"]
        tx_type = data["type"]
        tx_date = data.get("date", timezone.now().date())
        idempotency_key = data.get("idempotency_key") or self.request.headers.get(
            "Idempotency-Key"
        )
        if idempotency_key:
            data["idempotency_key"] = str(idempotency_key)[:100]
        else:
            data.pop("idempotency_key", None)
        if (
            self.request.user.role == "cashier"
            and tx_type != Transaction.Type.STUDENT_PAYMENT
        ):
            raise PermissionDenied("Les caissiers ne peuvent enregistrer que des paiements scolaires.")
        with db_transaction.atomic():
            if idempotency_key:
                existing = Transaction.objects.filter(
                    school_id=cash_box.school_id, idempotency_key=idempotency_key
                ).first()
                if existing:
                    serializer.instance = existing
                    return existing
            number = Transaction.allocate_number(cash_box, tx_type, tx_date)
            transaction = serializer.save(
                number=number, created_by=self.request.user,
                posted_at=timezone.now(),
            )
            self._audit("create", transaction)
            allocate_transaction(transaction, actor=self.request.user)
        return serializer.instance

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
        send_notification(
            "transaction_rejected",
            user=tx.created_by,
            school=tx.school,
            message=(
                f"La transaction {tx.number} de {tx.amount} {tx.currency} a été rejetée. "
                f"Motif : {reason}"
            ),
        )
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
        tx.save(update_fields=["status", "approved_by", "posted_at", "updated_at"])
        self._audit("approve", tx)
        allocate_transaction(tx, actor=request.user)
        send_notification(
            "transaction_approved",
            user=tx.created_by,
            school=tx.school,
            message=(
                f"La transaction {tx.number} de {tx.amount} {tx.currency} a été approuvée "
                "et comptabilisée."
            ),
        )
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
        if original.status in (Transaction.Status.REVERSED, Transaction.Status.REJECTED):
            return Response(
                {"detail": "Déjà extournée ou rejetée."},
                status=status.HTTP_409_CONFLICT,
            )
        if original.reversal_of_id:
            return Response(
                {"detail": "Une écriture d'extourne ne peut pas être extournée."},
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
                fee_item=original.fee_item,
                category=original.category,
                allocation_bucket=original.allocation_bucket,
                status=Transaction.Status.POSTED,
                reversal_of=original,
                approved_by=request.user,
                posted_at=timezone.now(),
            )
            Transaction.objects.filter(pk=original.pk).update(
                status=Transaction.Status.REVERSED
            )
            reverse_allocations(original, reason, actor=request.user)
        self._audit("reverse", reversal)
        send_notification(
            "transaction_reversed",
            user=original.created_by,
            school=original.school,
            message=(
                f"La transaction {original.number} de {original.amount} {original.currency} "
                f"a été extournée. Motif : {reason}"
            ),
        )
        return Response(TransactionSerializer(reversal).data)


class AllocationRuleViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "accountant"}
    queryset = AllocationRule.objects.all().select_related("school", "cash_box").prefetch_related("lines")
    serializer_class = AllocationRuleSerializer
    filterset_fields = ["school", "code", "is_active", "source_type"]


class AllocationViewSet(SchoolScopedViewSetMixin, viewsets.ReadOnlyModelViewSet):
    allowed_roles = {"promoter", "director", "accountant"}
    queryset = Allocation.objects.all().select_related(
        "source", "rule", "line", "cash_box"
    )
    serializer_class = AllocationSerializer
    filterset_fields = ["school", "source", "bucket", "status", "currency", "is_reversal"]


class RevenueAllocationReportView(APIView):
    """GET /finance/revenue-allocation/ — tableau financier et réconciliation."""

    permission_classes = [permissions.IsAuthenticated, RolePermission]
    allowed_roles = {"promoter", "director", "accountant"}

    @extend_schema(operation_id="revenue_allocation_report", responses=OpenApiTypes.OBJECT)
    def get(self, request):
        school_ids = accessible_school_ids(request.user)
        if school_ids is None:
            requested = request.query_params.get("school")
            school_ids = (
                [requested]
                if requested
                else list(School.objects.values_list("pk", flat=True))
            )
        elif not school_ids:
            raise PermissionDenied("Aucun établissement associé à votre compte.")
        report = revenue_allocation_report(
            school_ids, request.query_params.get("currency", "USD")
        )
        return Response(report)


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
