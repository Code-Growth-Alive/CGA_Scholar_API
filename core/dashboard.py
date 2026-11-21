"""Tableaux de bord du super administrateur (plateforme, multi-écoles)."""
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from academic.models import Class, Direction, Staff, Student
from attendance.models import AttendanceLine, AttendanceSession
from fees.models import StudentDebt
from payroll.models import Payslip
from saas.models import School, SchoolYear, Subscription
from treasury.models import CashBox, Transaction

from .models import AuditLog
from .permissions import IsSuperAdmin

User = get_user_model()

CURRENCIES = ("USD", "CDF")
MAX_PERIOD_DAYS = 365


def _money(value, currency=None):
    amount = (value or Decimal("0.00")).quantize(Decimal("0.01"))
    return f"{amount} {currency}" if currency else str(amount)


def _ratio(numerator, denominator):
    return round(numerator / denominator, 4) if denominator else 0.0


def _period_days(request):
    try:
        days = int(request.query_params.get("days", 30))
    except (TypeError, ValueError):
        days = 30
    return max(1, min(days, MAX_PERIOD_DAYS))


def _school_id(request):
    value = request.query_params.get("school")
    return value or None


def _by_currency(queryset, amount_field="amount"):
    result = {}
    for currency in CURRENCIES:
        total = (
            queryset.filter(currency=currency).aggregate(
                total=Sum(amount_field)
            )["total"]
            or Decimal("0.00")
        )
        result[currency] = _money(total)
    return result


class SuperAdminDashboardView(APIView):
    """GET /dashboard/super-admin/ — synthèse plateforme."""

    permission_classes = [IsSuperAdmin]

    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        return Response(build_overview(request))


class SuperAdminSchoolsView(APIView):
    """GET /dashboard/super-admin/schools/ — détail par école."""

    permission_classes = [IsSuperAdmin]

    @extend_schema(operation_id="super_admin_schools", responses=OpenApiTypes.OBJECT)
    def get(self, request):
        today = timezone.localdate()
        schools = School.objects.all().order_by("name")
        if _school_id(request):
            schools = schools.filter(pk=_school_id(request))

        rows = []
        for school in schools:
            active_subscription = (
                Subscription.objects.filter(
                    school=school,
                    start_date__lte=today,
                    end_date__gte=today,
                )
                .select_related("plan")
                .first()
            )
            active_year = (
                SchoolYear.objects.filter(school=school, is_active=True).first()
            )
            rows.append(
                {
                    "id": school.id,
                    "name": school.name,
                    "legal_name": school.legal_name,
                    "is_active": school.is_active,
                    "owner": str(school.owner) if school.owner else None,
                    "created_at": school.created_at,
                    "staff": Staff.objects.filter(school=school).count(),
                    "students": Student.objects.filter(school=school).count(),
                    "directions": Direction.objects.filter(school=school).count(),
                    "classes": Class.objects.filter(direction__school=school).count(),
                    "cash_boxes": CashBox.objects.filter(school=school).count(),
                    "attendance_sessions": AttendanceSession.objects.filter(
                        school=school
                    ).count(),
                    "active_school_year": active_year.name if active_year else None,
                    "subscription": (
                        {
                            "plan": active_subscription.plan.code,
                            "plan_name": active_subscription.plan.name,
                            "start_date": active_subscription.start_date,
                            "end_date": active_subscription.end_date,
                        }
                        if active_subscription
                        else None
                    ),
                }
            )
        return Response({"count": len(rows), "results": rows})


class SuperAdminUsersView(APIView):
    """GET /dashboard/super-admin/users/ — répartition des comptes."""

    permission_classes = [IsSuperAdmin]

    @extend_schema(operation_id="super_admin_users", responses=OpenApiTypes.OBJECT)
    def get(self, request):
        today = timezone.now()
        since = today - timedelta(days=_period_days(request))
        users = User.objects.all()

        labels = {value: label for value, label in User.Role.choices}
        by_role = []
        for row in users.values("role").annotate(count=Count("id")).order_by("role"):
            role = row["role"]
            by_role.append(
                {
                    "role": role or "none",
                    "label": labels.get(role, "Sans rôle"),
                    "count": row["count"],
                }
            )

        return Response(
            {
                "total": users.count(),
                "active": users.filter(is_active=True).count(),
                "inactive": users.filter(is_active=False).count(),
                "locked": users.filter(locked_until__gt=today).count(),
                "new_in_period": users.filter(date_joined__gte=since).count(),
                "period_days": _period_days(request),
                "by_role": by_role,
            }
        )


class SuperAdminSubscriptionsView(APIView):
    """GET /dashboard/super-admin/subscriptions/ — abonnements des écoles."""

    permission_classes = [IsSuperAdmin]

    @extend_schema(operation_id="super_admin_subscriptions", responses=OpenApiTypes.OBJECT)
    def get(self, request):
        today = timezone.localdate()
        subscriptions = Subscription.objects.select_related("school", "plan").order_by(
            "-start_date"
        )
        if _school_id(request):
            subscriptions = subscriptions.filter(school_id=_school_id(request))

        rows = [
            {
                "id": sub.id,
                "school": sub.school_id,
                "school_name": sub.school.name,
                "plan": sub.plan.code,
                "plan_name": sub.plan.name,
                "start_date": sub.start_date,
                "end_date": sub.end_date,
                "is_active": sub.start_date <= today <= sub.end_date,
            }
            for sub in subscriptions
        ]
        active = sum(1 for row in rows if row["is_active"])
        return Response(
            {
                "count": len(rows),
                "active": active,
                "inactive": len(rows) - active,
                "results": rows,
            }
        )


class SuperAdminActivityView(APIView):
    """GET /dashboard/super-admin/activity/ — dernières actions du journal d'audit."""

    permission_classes = [IsSuperAdmin]

    @extend_schema(operation_id="super_admin_activity", responses=OpenApiTypes.OBJECT)
    def get(self, request):
        try:
            limit = int(request.query_params.get("limit", 20))
        except (TypeError, ValueError):
            limit = 20
        limit = max(1, min(limit, 200))

        since = timezone.now() - timedelta(days=_period_days(request))
        logs = AuditLog.objects.select_related("user", "school").order_by("-timestamp")
        if _school_id(request):
            logs = logs.filter(school_id=_school_id(request))

        results = [
            {
                "id": log.id,
                "timestamp": log.timestamp,
                "user": log.user.username if log.user else None,
                "action": log.action,
                "entity": log.entity,
                "entity_id": log.entity_id,
                "school": log.school_id,
                "school_name": log.school.name if log.school else None,
                "ip": log.ip,
            }
            for log in logs[:limit]
        ]
        by_action = list(
            logs.filter(timestamp__gte=since)
            .values("action")
            .annotate(count=Count("id"))
            .order_by("-count")
        )
        return Response(
            {
                "count": logs.count(),
                "period_days": _period_days(request),
                "by_action": by_action,
                "results": results,
            }
        )


def build_overview(request):
    today = timezone.localdate()
    days = _period_days(request)
    since = today - timedelta(days=days)
    school_id = _school_id(request)

    schools = School.objects.all()
    users = User.objects.all()
    subscriptions = Subscription.objects.all()
    attendance_lines = AttendanceLine.objects.all()
    attendance_sessions = AttendanceSession.objects.all()
    debts = StudentDebt.objects.all()
    transactions = Transaction.objects.filter(status=Transaction.Status.POSTED)
    payslips = Payslip.objects.all()
    staff = Staff.objects.all()
    students = Student.objects.all()

    if school_id:
        schools = schools.filter(pk=school_id)
        subscriptions = subscriptions.filter(school_id=school_id)
        attendance_lines = attendance_lines.filter(session__school_id=school_id)
        attendance_sessions = attendance_sessions.filter(school_id=school_id)
        debts = debts.filter(student__school_id=school_id)
        transactions = transactions.filter(school_id=school_id)
        payslips = payslips.filter(school_id=school_id)
        staff = staff.filter(school_id=school_id)
        students = students.filter(school_id=school_id)

    recent_lines = attendance_lines.filter(session__date__gte=since)
    total_lines = recent_lines.count()
    present = recent_lines.filter(
        status__in=[AttendanceLine.Status.PRESENT, AttendanceLine.Status.LATE]
    ).count()
    late = recent_lines.filter(status=AttendanceLine.Status.LATE).count()
    absent = recent_lines.filter(status=AttendanceLine.Status.ABSENT).count()

    total_due = debts.aggregate(total=Sum("amount_due"))["total"] or Decimal("0.00")
    total_discount = (
        debts.aggregate(total=Sum("discount_amount"))["total"] or Decimal("0.00")
    )
    student_payments = transactions.filter(type=Transaction.Type.STUDENT_PAYMENT)
    inflow = transactions.filter(type__in=Transaction.INFLOW_TYPES)
    outflow = transactions.exclude(type__in=Transaction.INFLOW_TYPES)

    labels = {value: label for value, label in User.Role.choices}
    by_role = {
        (row["role"] or "none"): row["count"]
        for row in users.values("role").annotate(count=Count("id"))
    }

    plans = {}
    for sub in subscriptions.select_related("plan"):
        plans.setdefault(
            sub.plan.code,
            {"plan": sub.plan.code, "name": sub.plan.name, "count": 0},
        )
        plans[sub.plan.code]["count"] += 1

    payslip_status = {
        row["status"]: row["count"]
        for row in payslips.values("status").annotate(count=Count("id"))
    }

    return {
        "generated_at": timezone.now(),
        "period_days": days,
        "school_id": school_id,
        "schools": {
            "total": schools.count(),
            "active": schools.filter(is_active=True).count(),
            "new_in_period": schools.filter(created_at__date__gte=since).count(),
        },
        "users": {
            "total": users.count(),
            "active": users.filter(is_active=True).count(),
            "locked": users.filter(locked_until__gt=timezone.now()).count(),
            "new_in_period": users.filter(date_joined__gte=timezone.now() - timedelta(days=days)).count(),
            "by_role": [
                {
                    "role": role,
                    "label": labels.get(role if role != "none" else None, "Sans rôle"),
                    "count": count,
                }
                for role, count in sorted(by_role.items())
            ],
        },
        "academic": {
            "staff": staff.count(),
            "students": students.count(),
            "directions": Direction.objects.filter(
                **({} if not school_id else {"school_id": school_id})
            ).count(),
            "classes": Class.objects.filter(
                **({} if not school_id else {"direction__school_id": school_id})
            ).count(),
            "active_school_years": SchoolYear.objects.filter(is_active=True).filter(
                **({} if not school_id else {"school_id": school_id})
            ).count(),
        },
        "subscriptions": {
            "total": subscriptions.count(),
            "active": subscriptions.filter(
                start_date__lte=today, end_date__gte=today
            ).count(),
            "by_plan": sorted(plans.values(), key=lambda item: item["plan"]),
        },
        "attendance": {
            "sessions_in_period": attendance_sessions.filter(
                date__gte=since, date__lte=today
            ).count(),
            "lines_in_period": total_lines,
            "present": present - late,
            "late": late,
            "absent": absent,
            "rate": _ratio(present, total_lines),
        },
        "fees": {
            "debt_count": debts.count(),
            "total_due": _money(total_due),
            "total_discount": _money(total_discount),
            "net_due": _money(total_due - total_discount),
            "student_payments": _by_currency(student_payments),
        },
        "treasury": {
            "cash_boxes": CashBox.objects.filter(
                **({} if not school_id else {"school_id": school_id})
            ).count(),
            "transactions": transactions.count(),
            "inflow": _by_currency(inflow),
            "outflow": _by_currency(outflow),
            "net": {
                currency: _money(
                    (inflow.filter(currency=currency).aggregate(total=Sum("amount"))["total"] or Decimal("0"))
                    - (outflow.filter(currency=currency).aggregate(total=Sum("amount"))["total"] or Decimal("0"))
                )
                for currency in CURRENCIES
            },
        },
        "payroll": {
            "payslips": payslips.count(),
            "by_status": payslip_status,
        },
    }
