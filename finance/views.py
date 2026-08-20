import csv
import io
from django.db.models import Sum, Q
from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response

from .models import (
    CashRegister, CashRegisterBalance, FeeSchedule, Student, StudentClass,
    StudentPayment, OtherEntry, Expense,
)
from schools.models import SchoolYear
from .serializers import (
    CashRegisterSerializer,
    CashRegisterBalanceSerializer,
    FeeScheduleSerializer,
    StudentSerializer,
    StudentClassSerializer,
    StudentPaymentSerializer,
    OtherEntrySerializer,
    ExpenseSerializer,
)
from users.permissions import IsCaissier, IsDirecteurOrAbove, IsProviseurOrAbove


class CashRegisterViewSet(viewsets.ModelViewSet):
    """CRUD des caisses."""

    queryset = CashRegister.objects.select_related("school", "cashier").all()
    serializer_class = CashRegisterSerializer
    filterset_fields = ["school", "school_type", "is_active"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [IsDirecteurOrAbove()]


class CashRegisterBalanceViewSet(viewsets.ModelViewSet):
    """CRUD des relevés de caisse journaliers."""

    queryset = CashRegisterBalance.objects.select_related("cash_register").all()
    serializer_class = CashRegisterBalanceSerializer
    filterset_fields = ["cash_register", "balance_date"]

    def get_permissions(self):
        return [IsDirecteurOrAbove()]


class FeeScheduleViewSet(viewsets.ModelViewSet):
    """CRUD des tarifs scolaires."""

    queryset = FeeSchedule.objects.select_related(
        "school_year", "school_class"
    ).all()
    serializer_class = FeeScheduleSerializer
    filterset_fields = ["school_year", "school_class", "term"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [IsDirecteurOrAbove()]


class StudentViewSet(viewsets.ModelViewSet):
    """CRUD des élèves."""

    queryset = Student.objects.select_related("school").all()
    serializer_class = StudentSerializer
    search_fields = ["matricule", "first_name", "last_name", "parent_name"]
    filterset_fields = ["school", "gender", "is_active"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [IsProviseurOrAbove()]

    @action(
        detail=False,
        methods=["post"],
        parser_classes=[MultiPartParser, FormParser],
    )
    def import_csv(self, request):
        """
        Importer des élèves via un fichier CSV.
        Colonnes attendues: first_name, last_name, gender, parent_name, parent_phone, school
        """
        file = request.FILES.get("file")
        if not file:
            return Response(
                {"detail": "Aucun fichier fourni."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not file.name.endswith(".csv"):
            return Response(
                {"detail": "Seuls les fichiers CSV sont acceptés."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            decoded = file.read().decode("utf-8")
            reader = csv.DictReader(io.StringIO(decoded))
        except Exception:
            return Response(
                {"detail": "Erreur de lecture du fichier CSV."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        created = []
        errors = []
        for i, row in enumerate(reader, start=2):
            serializer = StudentSerializer(data={
                "first_name": row.get("first_name", "").strip(),
                "last_name": row.get("last_name", "").strip(),
                "gender": row.get("gender", "M").strip(),
                "parent_name": row.get("parent_name", "").strip(),
                "parent_phone": row.get("parent_phone", "").strip(),
                "school": row.get("school", "").strip(),
            })
            if serializer.is_valid():
                serializer.save()
                created.append(serializer.data)
            else:
                errors.append({"row": i, "errors": serializer.errors})

        return Response({
            "created": len(created),
            "errors": len(errors),
            "details": created,
            "error_details": errors,
        }, status=status.HTTP_201_CREATED)


class StudentClassViewSet(viewsets.ModelViewSet):
    """Affectation élèves ↔ classes."""

    queryset = StudentClass.objects.select_related(
        "student", "school_class", "school_year"
    ).all()
    serializer_class = StudentClassSerializer
    filterset_fields = ["school_class", "school_year", "student"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        from users.permissions import IsProviseurOrAbove
        return [IsProviseurOrAbove()]


class StudentPaymentViewSet(viewsets.ModelViewSet):
    """
    Paiements de frais scolaires.
    Le caissier enregistre les paiements de SA caisse uniquement.
    Le directeur/promoteur a accès en lecture.
    """

    queryset = StudentPayment.objects.select_related(
        "student", "school_class", "cash_register", "recorded_by"
    ).all()
    serializer_class = StudentPaymentSerializer
    search_fields = ["receipt_number", "student__first_name", "student__last_name"]
    filterset_fields = ["student", "school_class", "cash_register", "payment_method"]

    def get_permissions(self):
        if self.action in ("list", "retrieve", "receipt"):
            return [IsDirecteurOrAbove() | IsCaissier()]
        return [IsCaissier()]

    def perform_create(self, serializer):
        from receipts.utils import generate_receipt_number
        receipt = generate_receipt_number("REC", StudentPayment)
        serializer.save(
            recorded_by=self.request.user,
            receipt_number=receipt,
        )

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role in ("caissier_primaire", "caissier_secondaire"):
            return qs.filter(cash_register__cashier=user)
        return qs

    @action(detail=True, methods=["get"])
    def receipt(self, request, pk=None):
        """Génère le reçu PDF pour un paiement."""
        payment = self.get_object()
        from receipts.utils import generate_payment_receipt_pdf
        pdf = generate_payment_receipt_pdf(payment)
        return pdf


class OtherEntryViewSet(viewsets.ModelViewSet):
    """Autres entrées de fonds."""

    queryset = OtherEntry.objects.select_related("cash_register", "recorded_by").all()
    serializer_class = OtherEntrySerializer
    filterset_fields = ["cash_register", "source_type"]

    def get_permissions(self):
        if self.action in ("list", "retrieve", "receipt"):
            return [IsDirecteurOrAbove() | IsCaissier()]
        return [IsCaissier()]

    def perform_create(self, serializer):
        from receipts.utils import generate_receipt_number
        receipt = generate_receipt_number("ENT", OtherEntry)
        serializer.save(
            recorded_by=self.request.user,
            receipt_number=receipt,
        )

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role in ("caissier_primaire", "caissier_secondaire"):
            return qs.filter(cash_register__cashier=user)
        return qs

    @action(detail=True, methods=["get"])
    def receipt(self, request, pk=None):
        """Génère le bon d'entrée PDF."""
        entry = self.get_object()
        from receipts.utils import generate_entry_receipt_pdf
        pdf = generate_entry_receipt_pdf(entry)
        return pdf


class ExpenseViewSet(viewsets.ModelViewSet):
    """Sorties de fonds."""

    queryset = Expense.objects.select_related("cash_register", "recorded_by").all()
    serializer_class = ExpenseSerializer
    search_fields = ["receipt_number", "beneficiary"]
    filterset_fields = ["cash_register", "category"]

    def get_permissions(self):
        if self.action in ("list", "retrieve", "receipt"):
            return [IsDirecteurOrAbove() | IsCaissier()]
        return [IsCaissier()]

    def perform_create(self, serializer):
        from receipts.utils import generate_receipt_number
        receipt = generate_receipt_number("DEP", Expense)
        serializer.save(
            recorded_by=self.request.user,
            receipt_number=receipt,
        )

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role in ("caissier_primaire", "caissier_secondaire"):
            return qs.filter(cash_register__cashier=user)
        return qs

    @action(detail=True, methods=["get"])
    def receipt(self, request, pk=None):
        """Génère le bon de sortie PDF."""
        expense = self.get_object()
        from receipts.utils import generate_expense_receipt_pdf
        pdf = generate_expense_receipt_pdf(expense)
        return pdf


class DashboardView(viewsets.ViewSet):
    """Dashboard financier pour le directeur et promoteur."""

    permission_classes = [IsDirecteurOrAbove]

    @action(detail=False, methods=["get"])
    def financial(self, request):
        """Indicateurs financiers globaux."""
        school_id = request.query_params.get("school")
        if not school_id:
            return Response(
                {"detail": "Le paramètre 'school' est requis."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        today = timezone.now().date()
        month_start = today.replace(day=1)

        # Entrées du mois
        month_entries = OtherEntry.objects.filter(
            cash_register__school_id=school_id,
            entry_date__gte=month_start,
        ).aggregate(total=Sum("amount"))["total"] or 0

        # Paiements du mois
        month_payments = StudentPayment.objects.filter(
            cash_register__school_id=school_id,
            payment_date__gte=month_start,
        ).aggregate(total=Sum("amount"))["total"] or 0

        # Sorties du mois
        month_expenses = Expense.objects.filter(
            cash_register__school_id=school_id,
            expense_date__gte=month_start,
        ).aggregate(total=Sum("amount"))["total"] or 0

        # Solde par caisse
        registers = CashRegister.objects.filter(school_id=school_id)
        balances = [
            {
                "id": r.id,
                "name": r.name,
                "school_type": r.school_type,
                "balance": r.balance,
            }
            for r in registers
        ]

        return Response({
            "month": today.strftime("%Y-%m"),
            "month_entries": month_entries,
            "month_payments": month_payments,
            "month_expenses": month_expenses,
            "month_net": month_entries + month_payments - month_expenses,
            "cash_registers": balances,
        })

    @action(detail=False, methods=["get"])
    def cashflow(self, request):
        """Flux de trésorerie sur une période."""
        from django.db.models import Sum
        import datetime

        cash_register_id = request.query_params.get("cash_register")
        period = request.query_params.get("period", "month")

        today = timezone.now().date()
        if period == "week":
            start = today - datetime.timedelta(days=7)
        elif period == "year":
            start = today.replace(month=1, day=1)
        else:
            start = today.replace(day=1)

        if not cash_register_id:
            return Response(
                {"detail": "Le paramètre 'cash_register' est requis."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        entries = OtherEntry.objects.filter(
            cash_register_id=cash_register_id,
            entry_date__gte=start,
            entry_date__lte=today,
        ).aggregate(total=Sum("amount"))["total"] or 0

        payments = StudentPayment.objects.filter(
            cash_register_id=cash_register_id,
            payment_date__gte=start,
            payment_date__lte=today,
        ).aggregate(total=Sum("amount"))["total"] or 0

        expenses = Expense.objects.filter(
            cash_register_id=cash_register_id,
            expense_date__gte=start,
            expense_date__lte=today,
        ).aggregate(total=Sum("amount"))["total"] or 0

        return Response({
            "period": {"start": start, "end": today, "type": period},
            "entries": entries,
            "payments": payments,
            "total_income": entries + payments,
            "expenses": expenses,
            "net": entries + payments - expenses,
        })

    @action(detail=True, methods=["get"])
    def balance(self, request, pk=None):
        """Solde détaillé d'une caisse."""
        cash_register = CashRegister.objects.get(pk=pk)
        return Response({
            "id": cash_register.id,
            "name": cash_register.name,
            "school_type": cash_register.school_type,
            "balance": cash_register.balance,
        })

    @action(detail=False, methods=["get"])
    def solvency(self, request):
        """État de solvabilité des élèves."""
        from django.db.models import Sum

        school_id = request.query_params.get("school")
        if not school_id:
            return Response(
                {"detail": "Le paramètre 'school' est requis."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        school_class_id = request.query_params.get("class")
        status_filter = request.query_params.get("status")

        year = SchoolYear.objects.filter(
            school_id=school_id, is_active=True
        ).first()
        if not year:
            return Response(
                {"detail": "Aucune année scolaire active pour cette école."},
                status=status.HTTP_404_NOT_FOUND,
            )

        enrollments = StudentClass.objects.filter(
            school_year=year,
        )
        if school_class_id:
            enrollments = enrollments.filter(school_class_id=school_class_id)

        results = []
        for enrollment in enrollments:
            student = enrollment.student
            fees = FeeSchedule.objects.filter(
                school_year=year,
                school_class=enrollment.school_class,
            ).aggregate(total=Sum("amount"))["total"] or 0

            paid = StudentPayment.objects.filter(
                student=student,
                school_class=enrollment.school_class,
            ).aggregate(total=Sum("amount"))["total"] or 0

            remaining = max(0, fees - paid)

            if fees == 0:
                solvency = "no_fees"
            elif paid >= fees:
                solvency = "paid"
            elif paid > 0:
                solvency = "partial"
            else:
                solvency = "unpaid"

            if status_filter and solvency != status_filter:
                continue

            results.append({
                "student_id": student.id,
                "student_name": f"{student.first_name} {student.last_name}",
                "matricule": student.matricule,
                "class": enrollment.school_class.name,
                "total_due": fees,
                "total_paid": paid,
                "remaining": remaining,
                "status": solvency,
            })

        return Response({
            "school_year": year.name,
            "total_students": len(results),
            "students": results,
        })
