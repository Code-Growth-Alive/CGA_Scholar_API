from decimal import Decimal

from django.db import transaction
from django.db.models import DecimalField, F, OuterRef, Q, Subquery, Sum, Value
from django.db.models.functions import Coalesce
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.approvals import (
    ApprovalRequiredMixin,
    approval_required,
    create_request,
    pending_response,
    register_executor,
)
from core.models import ApprovalRequest
from core.views import AuditMixin, CreatedByMixin, SchoolScopedViewSetMixin

from .models import FeeItem, FeeScale, Installment, StudentDebt
from .serializers import (
    FeeConfigureSerializer,
    FeeItemSerializer,
    FeeScaleSerializer,
    InstallmentSerializer,
    StudentDebtSerializer,
)
from .services import apply_discount, generate_debts_for_scale


class FeeItemViewSet(
    ApprovalRequiredMixin, SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet
):
    """Rubriques de frais, limitables à une direction et/ou à des classes.

    ``?school_class=<id>`` ne renvoie que les rubriques applicables à cette classe.
    """

    permission_scope = "fees"
    action_permissions = {"configure_scales": "fees.manage"}
    direction_lookup = "direction"
    direction_nullable = True
    queryset = FeeItem.objects.all().prefetch_related("classes")
    serializer_class = FeeItemSerializer
    filterset_fields = ["school", "direction", "is_active"]
    search_fields = ["label"]

    def get_queryset(self):
        queryset = super().get_queryset()
        class_id = self.request.query_params.get("school_class")
        if class_id and class_id.isdigit():
            from academic.models import Class

            school_class = Class.objects.filter(pk=int(class_id)).first()
            if school_class is None:
                return queryset.none()
            queryset = queryset.filter(
                Q(direction__isnull=True) | Q(direction_id=school_class.direction_id)
            ).filter(Q(classes__isnull=True) | Q(classes=school_class)).distinct()
        return queryset

    @extend_schema(request=FeeConfigureSerializer, responses=FeeScaleSerializer(many=True))
    @action(detail=True, methods=["post"], url_path="configure-scales")
    def configure_scales(self, request, pk=None):
        """POST /fee-items/{id}/configure-scales/ — même montant pour les classes visées.

        Crée ou met à jour les barèmes, puis génère les dettes des élèves
        déjà inscrits (aucun solde nul pour une rubrique nouvellement créée).
        """
        from academic.models import Class
        from core.validation import validate_school_year_open
        from saas.models import SchoolYear

        fee_item = self.get_object()
        serializer = FeeConfigureSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        year = SchoolYear.objects.filter(
            pk=data["school_year"], school_id=fee_item.school_id
        ).first()
        if year is None:
            return Response(
                {"school_year": ["Année scolaire introuvable dans cet établissement."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        validate_school_year_open(year)
        targets = fee_item.applicable_classes()
        if data.get("classes"):
            requested = set(data["classes"])
            targets = targets.filter(pk__in=requested)
            invalid = requested - set(targets.values_list("pk", flat=True))
            if invalid:
                return Response(
                    {"classes": [f"Classes hors de la portée de la rubrique : {sorted(invalid)}."]},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        scales = []
        with transaction.atomic():
            for school_class in targets.select_related("direction"):
                scale, _ = FeeScale.objects.update_or_create(
                    fee_item=fee_item,
                    school_class=school_class,
                    school_year=year,
                    defaults={"amount": data["amount"], "currency": data["currency"]},
                )
                generate_debts_for_scale(scale)
                scales.append(scale)
            self._audit("configure_scales", fee_item)
        return Response(FeeScaleSerializer(scales, many=True).data)


class FeeScaleViewSet(
    ApprovalRequiredMixin, SchoolScopedViewSetMixin, AuditMixin, viewsets.ModelViewSet
):
    """Barèmes. Créer ou modifier un barème génère les dettes des élèves inscrits."""

    permission_scope = "fees"
    school_lookup = "school_year__school"
    direction_lookup = "school_class__direction"
    school_year_lookup = "school_year"
    queryset = FeeScale.objects.all().select_related(
        "fee_item", "school_class", "school_year"
    )
    serializer_class = FeeScaleSerializer
    filterset_fields = ["fee_item", "school_class", "school_year", "currency"]

    def perform_create(self, serializer):
        with transaction.atomic():
            scale = super().perform_create(serializer)
            generate_debts_for_scale(scale)

    def perform_update(self, serializer):
        with transaction.atomic():
            scale = super().perform_update(serializer)
            generate_debts_for_scale(scale)


class InstallmentViewSet(SchoolScopedViewSetMixin, AuditMixin, viewsets.ModelViewSet):
    permission_scope = "fees"
    school_lookup = "fee_scale__school_year__school"
    queryset = Installment.objects.all().select_related("fee_scale")
    serializer_class = InstallmentSerializer
    filterset_fields = ["fee_scale", "rank"]


def _discount_executor(debt, payload, actor):
    apply_discount(debt, payload.get("discount_amount"), payload.get("discount_reason"), actor)
    return StudentDebtSerializer(debt).data


register_executor("fees.StudentDebt", ApprovalRequest.Action.DISCOUNT, _discount_executor)


class StudentDebtViewSet(
    ApprovalRequiredMixin, SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet
):
    """Dettes des élèves. ``?outstanding=true`` : soldes restant dus (y compris
    les dettes sans aucun paiement)."""

    permission_scope = "debts"
    action_permissions = {"discount": ("debts.discount", "debts.manage")}
    school_lookup = "school_year__school"
    direction_lookup = "student__class_history__school_class__direction"
    school_year_lookup = "school_year"
    queryset = StudentDebt.objects.all().select_related(
        "student", "fee_item", "school_year"
    )
    serializer_class = StudentDebtSerializer
    filterset_fields = ["student", "fee_item", "school_year", "currency"]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.query_params.get("outstanding", "").lower() in {"1", "true", "yes"}:
            from treasury.models import Transaction

            paid = (
                Transaction.objects.filter(
                    student_id=OuterRef("student_id"),
                    fee_item_id=OuterRef("fee_item_id"),
                    applied_currency=OuterRef("currency"),
                    type=Transaction.Type.STUDENT_PAYMENT,
                    status=Transaction.Status.POSTED,
                    date__gte=OuterRef("school_year__start_date"),
                    date__lte=OuterRef("school_year__end_date"),
                )
                .values("student_id")
                .annotate(total=Sum("applied_amount"))
                .values("total")[:1]
            )
            money = DecimalField(max_digits=14, decimal_places=2)
            queryset = queryset.annotate(
                net_due_value=F("amount_due") - F("discount_amount"),
                paid_total=Coalesce(
                    Subquery(paid, output_field=money), Value(Decimal("0.00")), output_field=money
                ),
            ).filter(net_due_value__gt=F("paid_total"))
        return queryset

    @action(detail=True, methods=["post"])
    def discount(self, request, pk=None):
        """POST /debts/{id}/discount/ — remise ; soumise au promoteur si nécessaire."""
        debt = self.get_object()
        reason = request.data.get("discount_reason")
        if not reason:
            return Response(
                {"discount_reason": ["Un motif est requis."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        school = debt.school_year.school
        if approval_required(request, school):
            approval = create_request(
                request,
                school=school,
                action=ApprovalRequest.Action.DISCOUNT,
                instance=debt,
                payload={
                    "discount_amount": request.data.get("discount_amount"),
                    "discount_reason": reason,
                },
                reason=reason,
            )
            return pending_response(approval)
        apply_discount(debt, request.data.get("discount_amount"), reason, request.user)
        return Response(StudentDebtSerializer(debt).data)
