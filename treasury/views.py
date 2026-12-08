from decimal import Decimal

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction as db_transaction
from django.db.models import CharField, OuterRef, Q, Subquery, Sum
from django.db.models.functions import Cast
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from core.approvals import (
    approval_required,
    create_request,
    pending_response,
    register_executor,
)
from core.models import ApprovalRequest
from core.notifications import send_notification
from core.rbac import has_permission, request_permissions, scoped_cash_box_id
from core.views import (
    AuditMixin,
    CreatedByMixin,
    RolePermission,
    SchoolScopedViewSetMixin,
    accessible_school_ids,
)
from core.approvals import ApprovalRequiredMixin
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
from .services import (
    OUTFLOW_TYPES,
    allocate_transaction,
    flow_permission,
    latest_rate,
    requires_outflow_approval,
    check_cash_available,
    reverse_transaction,
    revenue_allocation_report,
)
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

TRANSACTION_READ = ("transactions.view", "finance.inflow", "finance.outflow", "finance.disburse")

# Sorties qu'un percepteur doit voir : à décaisser, décaissées, extournées.
DISBURSEMENT_STATUSES = (
    Transaction.Status.APPROVED,
    Transaction.Status.POSTED,
    Transaction.Status.REVERSED,
)


def _cash_box_scope(request, queryset, box_field):
    """Caissier / Percepteur : uniquement sa caisse (affiliation ou caissier attitré)."""
    box_id = scoped_cash_box_id(request)
    if box_id is not None:
        return queryset.filter(**{box_field: box_id})
    if not has_permission(request, "transactions.view") and (
        has_permission(request, "finance.inflow") or has_permission(request, "finance.disburse")
    ) and not has_permission(request, "finance.outflow"):
        assigned = CashBox.objects.filter(cashier=request.user).values("pk")
        if assigned.exists():
            return queryset.filter(**{f"{box_field}__in": assigned})
    return queryset


def visible_transaction_types(request):
    """Types d'opérations visibles : toutes (transactions.view) ou celles du flux géré."""
    perms = request_permissions(request)
    if "transactions.view" in perms or "approvals.decide" in perms:
        return None
    types = []
    if "finance.inflow" in perms:
        types.extend(Transaction.INFLOW_TYPES)
    if "finance.outflow" in perms:
        types.extend(OUTFLOW_TYPES)
    return types


class CashBoxViewSet(SchoolScopedViewSetMixin, AuditMixin, viewsets.ModelViewSet):
    permission_scope = "cashboxes"
    action_permissions = {"journal": TRANSACTION_READ}
    direction_lookup = "direction"
    queryset = CashBox.objects.all().select_related("direction", "cashier")
    serializer_class = CashBoxSerializer
    filterset_fields = ["school", "direction", "is_active"]
    search_fields = ["code", "label"]

    def get_queryset(self):
        return _cash_box_scope(self.request, super().get_queryset(), "pk").distinct()

    @action(detail=True, methods=["get"])
    def journal(self, request, pk=None):
        """GET /cash-boxes/{id}/journal/?from=&to=&type=&currency=&school_year= — journal d'une caisse."""
        box = self.get_object()
        qs = box.transactions.all()
        types = visible_transaction_types(request)
        if types is not None:
            qs = qs.filter(type__in=types)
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
        year = self.selected_school_year()
        if year is not None and year.school_id == box.school_id:
            qs = qs.filter(date__range=(year.start_date, year.end_date))
        return Response(TransactionSerializer(qs, many=True).data)


class ExpenseCategoryViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    permission_scope = "expense_categories"
    direction_lookup = "direction"
    direction_nullable = True
    queryset = ExpenseCategory.objects.all()
    serializer_class = ExpenseCategorySerializer
    filterset_fields = ["school", "direction", "is_active"]


class ExchangeRateViewSet(
    ApprovalRequiredMixin, SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet
):
    """Taux de change. Lecture : caisse, comptabilité ; définition : promoteur."""

    permission_scope = "exchange_rates"
    action_permissions = {"current": "exchange_rates.view"}
    queryset = ExchangeRate.objects.all()
    serializer_class = ExchangeRateSerializer
    filterset_fields = ["school", "date", "source_currency", "target_currency"]
    ordering = ["-date", "-id"]

    def perform_create(self, serializer):
        instance = serializer.save(set_by=self.request.user, created_by=self.request.user)
        self._audit("create", instance)

    @extend_schema(responses=ExchangeRateSerializer)
    @action(detail=False, methods=["get"])
    def current(self, request):
        """GET /exchange-rates/current/?source=USD&target=CDF&date= — taux en vigueur."""
        from core.tenancy import resolve_active_school_id

        school_id = resolve_active_school_id(request, required=True)
        source = (request.query_params.get("source") or "USD").upper()
        target = (request.query_params.get("target") or "CDF").upper()
        rate = latest_rate(school_id, source, target, request.query_params.get("date") or None)
        if rate is None:
            return Response(
                {"detail": f"Aucun taux {source}→{target} défini."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(ExchangeRateSerializer(rate).data)


def _notify_disbursement_ready(tx):
    """Prévient le percepteur de la caisse qu'une sortie est à décaisser."""
    message = (
        f"Sortie {tx.number} de {tx.amount} {tx.currency} validée : à décaisser "
        f"sur la caisse {tx.cash_box.code}. Motif : {tx.reason or '—'}"
    )
    cashier = getattr(tx.cash_box, "cashier", None)
    if cashier is not None:
        send_notification(
            "disbursement_ready", user=cashier, school=tx.school,
            include_school=False, include_admins=False, message=message,
        )
    else:
        send_notification(
            "disbursement_ready", school=tx.school, include_admins=False, message=message,
        )


class DisburseSerializer(serializers.Serializer):
    reference = serializers.CharField(
        required=False, allow_blank=True, max_length=100,
        help_text="Numéro de bon de sortie ou de pièce justificative.",
    )
    counterparty = serializers.CharField(
        required=False, allow_blank=True, max_length=255,
        help_text="Bénéficiaire qui reçoit l'argent.",
    )


def _reverse_executor(original, payload, actor):
    return TransactionSerializer(reverse_transaction(original, payload.get("reason"), actor)).data


register_executor("treasury.Transaction", ApprovalRequest.Action.REVERSE, _reverse_executor)


class TransactionViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    """Opérations de caisse.

    * Entrées (paiements des élèves, autres recettes) : ``finance.inflow``
      (Caissier / Percepteur, Comptable), comptabilisées immédiatement.
    * Sorties (dépenses, dépôts, salaires) en trois temps :

      1. le Préfet (``finance.outflow``) enregistre la demande →
         « En attente d'approbation » ;
      2. le Promoteur (``approvals.decide``) la valide → « Approuvé — à
         décaisser » (ou la rejette) ;
      3. le Percepteur (``finance.disburse``) effectue la sortie d'argent sur sa
         caisse → « Comptabilisé ».

      En mode « seuil » (paramètres), une sortie sous le seuil passe
      directement à l'étape 3.
    * Extourne : directe pour le promoteur, sinon demande d'approbation.

    ``?flow=in|out`` filtre par sens ; ``?status=APPROVED`` liste les sorties à
    décaisser ; ``?school_year=`` filtre par année scolaire.
    """

    http_method_names = ["get", "post", "head", "options"]
    action_permissions = {
        "list": TRANSACTION_READ,
        "retrieve": TRANSACTION_READ,
        "summary": TRANSACTION_READ,
        "create": ("finance.inflow", "finance.outflow"),
        "approve": "approvals.decide",
        "reject": "approvals.decide",
        "disburse": "finance.disburse",
        "reverse": ("approvals.decide", "finance.inflow", "finance.outflow"),
    }
    direction_lookup = "cash_box__direction"
    school_year_date_field = "date"
    queryset = Transaction.objects.all().select_related(
        "cash_box", "student", "fee_item", "category"
    )
    serializer_class = TransactionSerializer
    filterset_fields = ["cash_box", "type", "status", "currency", "student", "allocation_bucket"]

    def get_queryset(self):
        queryset = _cash_box_scope(self.request, super().get_queryset(), "cash_box")
        types = visible_transaction_types(self.request)
        if types is not None:
            visible = Q(type__in=types)
            if has_permission(self.request, "finance.disburse"):
                visible |= Q(type__in=OUTFLOW_TYPES, status__in=DISBURSEMENT_STATUSES)
            queryset = queryset.filter(visible)
        flow = (self.request.query_params.get("flow") or "").lower()
        if flow in ("in", "inflow", "entrees", "entrées"):
            queryset = queryset.filter(type__in=Transaction.INFLOW_TYPES)
        elif flow in ("out", "outflow", "sorties"):
            queryset = queryset.filter(type__in=OUTFLOW_TYPES)
        pending_reversal = ApprovalRequest.objects.filter(
            entity="treasury.Transaction",
            entity_id=Cast(OuterRef("pk"), CharField()),
            action=ApprovalRequest.Action.REVERSE,
            status=ApprovalRequest.Status.PENDING,
        ).values("pk")[:1]
        return queryset.distinct().annotate(pending_reversal_id=Subquery(pending_reversal))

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
        try:
            return super().create(request, *args, **kwargs)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"detail": exc.messages})

    def perform_create(self, serializer):
        data = serializer.validated_data
        cash_box = data["cash_box"]
        tx_type = data["type"]
        tx_date = data.get("date", timezone.localdate())
        if not has_permission(self.request, flow_permission(tx_type)):
            raise PermissionDenied(
                "Votre rôle ne permet pas d'enregistrer des entrées."
                if tx_type in Transaction.INFLOW_TYPES
                else "Votre rôle ne permet pas d'enregistrer des sorties."
            )
        box_scope = scoped_cash_box_id(self.request)
        if box_scope is not None and cash_box.pk != box_scope:
            raise PermissionDenied("Vous ne pouvez opérer que sur votre caisse.")
        amount = data.get("amount")
        if amount is None or amount <= 0:
            raise serializers.ValidationError({"amount": "Le montant doit être positif."})
        idempotency_key = data.get("idempotency_key") or self.request.headers.get(
            "Idempotency-Key"
        )
        if idempotency_key:
            data["idempotency_key"] = str(idempotency_key)[:100]
        else:
            data.pop("idempotency_key", None)
        with db_transaction.atomic():
            if idempotency_key:
                existing = Transaction.objects.filter(
                    school_id=cash_box.school_id, idempotency_key=data["idempotency_key"]
                ).first()
                if existing:
                    serializer.instance = existing
                    return existing
            probe = Transaction(
                school_id=cash_box.school_id, type=tx_type, amount=amount,
                currency=data["currency"], date=tx_date,
            )
            is_outflow = tx_type in OUTFLOW_TYPES
            is_approver = has_permission(self.request, "approvals.decide")
            pending = is_outflow and requires_outflow_approval(probe) and not is_approver
            number = Transaction.allocate_number(cash_box, tx_type, tx_date)
            extra = {"number": number, "created_by": self.request.user}
            if pending:
                extra["status"] = Transaction.Status.PENDING_APPROVAL
            elif is_outflow:
                # Validée (ou sans validation requise) : reste à décaisser.
                extra["status"] = Transaction.Status.APPROVED
                if is_approver:
                    extra["approved_by"] = self.request.user
            else:
                extra["status"] = Transaction.Status.POSTED
                extra["posted_at"] = timezone.now()
            transaction = serializer.save(**extra)
            self._audit("create", transaction)
            if pending:
                send_notification(
                    "approval_requested",
                    school=transaction.school,
                    include_admins=False,
                    message=(
                        f"Demande de sortie {transaction.number} de {transaction.amount} "
                        f"{transaction.currency} à valider. Motif : {transaction.reason or '—'}"
                    ),
                )
            elif is_outflow:
                _notify_disbursement_ready(transaction)
            else:
                allocate_transaction(transaction, actor=self.request.user)
        return serializer.instance

    @extend_schema(responses=OpenApiTypes.OBJECT)
    @action(detail=False, methods=["get"])
    def summary(self, request):
        """GET /transactions/summary/?school_year=&from=&to= — entrées, sorties et solde par devise."""
        queryset = self.filter_queryset(self.get_queryset()).filter(
            status=Transaction.Status.POSTED
        )
        if request.query_params.get("from"):
            queryset = queryset.filter(date__gte=request.query_params["from"])
        if request.query_params.get("to"):
            queryset = queryset.filter(date__lte=request.query_params["to"])
        result = {}
        for currency in ("USD", "CDF"):
            scoped = queryset.filter(currency=currency)
            inflow = scoped.filter(type__in=Transaction.INFLOW_TYPES).aggregate(
                total=Sum("amount")
            )["total"] or Decimal("0.00")
            outflow = scoped.filter(type__in=OUTFLOW_TYPES).aggregate(
                total=Sum("amount")
            )["total"] or Decimal("0.00")
            cents = Decimal("0.01")
            result[currency] = {
                "inflow": str(inflow.quantize(cents)),
                "outflow": str(outflow.quantize(cents)),
                "net": str((inflow - outflow).quantize(cents)),
            }
        pending = self.get_queryset().filter(status=Transaction.Status.PENDING_APPROVAL)
        to_disburse = self.get_queryset().filter(status=Transaction.Status.APPROVED)
        awaiting = {}
        for currency in ("USD", "CDF"):
            total = to_disburse.filter(currency=currency).aggregate(total=Sum("amount"))["total"]
            awaiting[currency] = str((total or Decimal("0.00")).quantize(Decimal("0.01")))
        return Response({
            "totals": result,
            "pending_approval": pending.count(),
            "awaiting_disbursement": to_disburse.count(),
            "awaiting_disbursement_amounts": awaiting,
        })

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        """POST /transactions/{id}/reject/ — rejette une sortie non encore décaissée (promoteur)."""
        tx = self.get_object()
        if tx.status not in (Transaction.Status.PENDING_APPROVAL, Transaction.Status.APPROVED):
            return Response(
                {"detail": "Seules les sorties non encore décaissées peuvent être rejetées."},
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
        """POST /transactions/{id}/approve/ — validation du promoteur.

        Sortie : En attente d'approbation -> Approuvé — à décaisser ; le
        percepteur effectue ensuite la sortie d'argent (``/disburse/``).
        Entrée en attente (synchronisation) : -> Comptabilisé.
        """
        tx = self.get_object()
        if tx.status != Transaction.Status.PENDING_APPROVAL:
            return Response(
                {"detail": "Seules les transactions en attente peuvent être approuvées."},
                status=status.HTTP_409_CONFLICT,
            )
        if tx.type in Transaction.INFLOW_TYPES:
            # Entrée en attente (synchronisation hors ligne) : comptabilisée.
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
                    f"La transaction {tx.number} de {tx.amount} {tx.currency} a été "
                    "approuvée et comptabilisée."
                ),
            )
            return Response(TransactionSerializer(tx).data)
        tx.status = Transaction.Status.APPROVED
        tx.approved_by = request.user
        tx.save(update_fields=["status", "approved_by", "updated_at"])
        self._audit("approve", tx)
        send_notification(
            "transaction_approved",
            user=tx.created_by,
            school=tx.school,
            message=(
                f"La sortie {tx.number} de {tx.amount} {tx.currency} a été validée "
                "par le promoteur ; elle attend le décaissement par le percepteur."
            ),
        )
        _notify_disbursement_ready(tx)
        return Response(TransactionSerializer(tx).data)

    @extend_schema(request=DisburseSerializer, responses=TransactionSerializer)
    @action(detail=True, methods=["post"])
    def disburse(self, request, pk=None):
        """POST /transactions/{id}/disburse/ — sortie d'argent par le percepteur.

        Approuvé — à décaisser -> Comptabilisé, sur la caisse de l'opération.
        Une sortie en espèces ne peut pas dépasser le solde de la caisse.
        """
        tx = self.get_object()
        if tx.status != Transaction.Status.APPROVED:
            return Response(
                {"detail": "Seules les sorties validées par le promoteur peuvent être décaissées."},
                status=status.HTTP_409_CONFLICT,
            )
        box_scope = scoped_cash_box_id(request)
        if box_scope is not None and tx.cash_box_id != box_scope:
            raise PermissionDenied("Cette sortie doit être décaissée sur une autre caisse.")
        payload = DisburseSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        with db_transaction.atomic():
            tx = Transaction.objects.select_for_update().get(pk=tx.pk)
            if tx.status != Transaction.Status.APPROVED:
                return Response(
                    {"detail": "Cette sortie a déjà été traitée."},
                    status=status.HTTP_409_CONFLICT,
                )
            check_cash_available(tx.cash_box, tx.currency, tx.amount, tx.method)
            for field in ("reference", "counterparty"):
                if payload.validated_data.get(field):
                    setattr(tx, field, payload.validated_data[field])
            now = timezone.now()
            tx.status = Transaction.Status.POSTED
            tx.disbursed_by = request.user
            tx.disbursed_at = now
            tx.posted_at = now
            try:
                tx.save(update_fields=[
                    "status", "disbursed_by", "disbursed_at", "posted_at",
                    "reference", "counterparty", "updated_at",
                ])
            except DjangoValidationError as exc:
                raise serializers.ValidationError({"detail": exc.messages})
            self._audit("disburse", tx)
            allocate_transaction(tx, actor=request.user)
        if tx.created_by_id:
            send_notification(
                "transaction_disbursed",
                user=tx.created_by,
                school=tx.school,
                include_school=False,
                message=(
                    f"La sortie {tx.number} de {tx.amount} {tx.currency} a été décaissée "
                    f"par {request.user.get_full_name() or request.user.username}."
                ),
            )
        return Response(TransactionSerializer(tx).data)

    @action(detail=True, methods=["post"])
    def reverse(self, request, pk=None):
        """POST /transactions/{id}/reverse/ — écriture inverse.

        Le promoteur extourne directement ; les autres rôles créent une
        demande d'approbation (réponse 202).
        """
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
        if original.status != Transaction.Status.POSTED:
            return Response(
                {"detail": "Seules les transactions comptabilisées peuvent être extournées."},
                status=status.HTTP_409_CONFLICT,
            )
        if original.reversal_of_id:
            return Response(
                {"detail": "Une écriture d'extourne ne peut pas être extournée."},
                status=status.HTTP_409_CONFLICT,
            )
        if not has_permission(request, "approvals.decide") and not has_permission(
            request, flow_permission(original.type)
        ):
            raise PermissionDenied("Votre rôle ne permet pas d'extourner cette opération.")
        if approval_required(request, original.school):
            approval = create_request(
                request,
                school=original.school,
                action=ApprovalRequest.Action.REVERSE,
                instance=original,
                payload={"reason": reason},
                reason=reason,
            )
            return pending_response(approval)
        try:
            reversal = reverse_transaction(original, reason, request.user)
        except DjangoValidationError as exc:
            return Response({"detail": exc.messages}, status=status.HTTP_409_CONFLICT)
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
    """Règles de répartition des recettes (ex. 60/40, 70/30) : paramètre du promoteur."""

    permission_scope = "settings"
    action_permissions = {
        "list": ("finance.reports", "settings.manage"),
        "retrieve": ("finance.reports", "settings.manage"),
    }
    queryset = AllocationRule.objects.all().select_related("school", "cash_box").prefetch_related("lines")
    serializer_class = AllocationRuleSerializer
    filterset_fields = ["school", "code", "is_active", "source_type"]


class AllocationViewSet(SchoolScopedViewSetMixin, viewsets.ReadOnlyModelViewSet):
    required_permissions = "finance.reports"
    queryset = Allocation.objects.all().select_related(
        "source", "rule", "line", "cash_box"
    )
    serializer_class = AllocationSerializer
    filterset_fields = ["school", "source", "bucket", "status", "currency", "is_reversal"]


class RevenueAllocationReportView(APIView):
    """GET /finance/revenue-allocation/ — tableau financier et réconciliation."""

    permission_classes = [permissions.IsAuthenticated, RolePermission]
    required_permissions = "finance.reports"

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
    required_permissions = TRANSACTION_READ
    school_lookup = "transaction__school"
    queryset = Attachment.objects.all()
    serializer_class = AttachmentSerializer
    filterset_fields = ["transaction"]


class CashClosureViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    action_permissions = {
        "list": ("cash_closures.manage", "transactions.view"),
        "retrieve": ("cash_closures.manage", "transactions.view"),
    }
    required_permissions = "cash_closures.manage"
    school_year_date_field = "date"
    queryset = CashClosure.objects.all().select_related("cash_box")
    serializer_class = CashClosureSerializer
    filterset_fields = ["cash_box", "date", "currency"]

    def get_queryset(self):
        return _cash_box_scope(self.request, super().get_queryset(), "cash_box")
