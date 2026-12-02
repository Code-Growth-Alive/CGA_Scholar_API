"""Crée un jeu de données de démonstration complet et idempotent.

Usage :
    python manage.py seed_demo [--reset]
    python saas/management/commands/seed_demo.py [--reset]

Tous les comptes créés utilisent le mot de passe : 123456789
Ne lancez cette commande que dans une base de développement ou de test.
"""
if __name__ == "__main__":
    import sys
    from pathlib import Path

    project_root = Path(__file__).resolve().parents[3]
    sys.path.insert(0, str(project_root))
    from manage import main

    sys.argv = [str(project_root / "manage.py"), "seed_demo", *sys.argv[1:]]
    main()
    sys.exit(0)

from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from academic.models import (
    Assignment,
    Class,
    Direction,
    Staff,
    Student,
    StudentClassHistory,
)
from attendance.models import AttendanceCorrection, AttendanceLine, AttendanceSession
from fees.models import FeeItem, FeeScale, Installment, StudentDebt
from fees.services import generate_debts_for_year
from payroll.models import Payslip, PayslipLine, SalaryAdvance, SalaryContract
from saas.models import (
    Feature,
    Plan,
    RoleDefinition,
    School,
    SchoolSettings,
    SchoolYear,
    Subscription,
    User,
    UserSchoolMembership,
)
from treasury.models import (
    Attachment,
    Allocation,
    CashBox,
    CashClosure,
    ExchangeRate,
    ExpenseCategory,
    Transaction,
)
from treasury.services import allocate_transaction, default_school_fee_rule

PASSWORD = "123456789"
DEMO_SCHOOL = "École Démo CGA"
DEMO_YEAR = "2026-2027"
PAYSLIP_PERIOD = "2026-10"
ATTENDANCE_START = date(2026, 9, 28)

STATUS_CYCLE = [
    AttendanceLine.Status.PRESENT,
    AttendanceLine.Status.PRESENT,
    AttendanceLine.Status.ABSENT,
    AttendanceLine.Status.LATE,
    AttendanceLine.Status.PRESENT,
]

STAFF_ACCOUNTS = [
    # username, first, last, role, staff_type, direction_code, employee_number
    ("promoteur", "Paul", "Mukendi", User.Role.PROMOTER, Staff.StaffType.ADMIN, None, "E-ADM-001"),
    ("directeur", "Alice", "Kabila", User.Role.DIRECTOR, Staff.StaffType.ADMIN, "PRIMARY", "E-ADM-002"),
    ("proviseur", "Joseph", "Kalala", User.Role.SUPERVISOR, Staff.StaffType.ADMIN, None, "E-ADM-003"),
    ("prefet", "Thérèse", "Mwamba", User.Role.PREFECT, Staff.StaffType.ADMIN, None, "E-ADM-007"),
    ("caissier", "Rose", "Mbala", User.Role.CASHIER, Staff.StaffType.ADMIN, "PRIMARY", "E-ADM-004"),
    ("caissier2", "Pierre", "Ngoy", User.Role.CASHIER, Staff.StaffType.ADMIN, "SECONDARY", "E-ADM-005"),
    ("comptable", "Marie", "Ilunga", User.Role.ACCOUNTANT, Staff.StaffType.ADMIN, None, "E-ADM-006"),
    ("enseignant1", "Jean", "Kanku", None, Staff.StaffType.TEACHER, "PRIMARY", "E-ENS-001"),
    ("enseignant2", "Claudine", "Mbuyi", None, Staff.StaffType.TEACHER, None, "E-ENS-002"),
    ("enseignant3", "Michel", "Tshibanda", None, Staff.StaffType.TEACHER, "SECONDARY", "E-ENS-003"),
]

STUDENT_ACCOUNTS = [
    # username, first, last, matricule, class_name, direction_code, sexe
    ("eleve1", "Emma", "Nsimba", "ELV-2026-00001", "1re Primaire", "PRIMARY", "female"),
    ("eleve2", "David", "Lukusa", "ELV-2026-00002", "1re Primaire", "PRIMARY", "male"),
    ("eleve3", "Sarah", "Mputu", "ELV-2026-00003", "6e Secondaire", "SECONDARY", "female"),
    ("eleve4", "Kevin", "Banza", "ELV-2026-00004", "6e Secondaire", "SECONDARY", "male"),
    ("eleve5", "Grâce", "Kanku", "ELV-2026-00005", "3e Commerciale", "SECONDARY", "female"),
]

CLASSES = [
    ("1re Primaire", "PRIMARY", "1", None),
    ("6e Secondaire", "SECONDARY", "6", None),
    ("3e Commerciale", "SECONDARY", "3", "Commerciale et gestion"),
]

FEES = [
    ("Frais de scolarité", Decimal("300.00"), "USD"),
    ("Frais d'inscription", Decimal("50.00"), "USD"),
    ("Frais de fonctionnement", Decimal("25.00"), "USD"),
]

# Rubrique limitée à une direction et à une classe précise.
RESTRICTED_FEE = ("Location de salle", Decimal("20.00"), "USD", "SECONDARY", ["3e Commerciale"])

class Command(BaseCommand):
    help = f"Crée un jeu de données de démonstration complet (mot de passe : {PASSWORD})."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Supprime les données de démonstration existantes avant de recréer.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            self._reset()
            self.stdout.write("Données de démonstration supprimées.")

        school = self._school()
        self._validate_demo_accounts(school)
        self._roles()
        year = self._school_year(school)
        directions = self._directions(school)
        classes = self._classes(directions)
        self._subscription(school)
        SchoolSettings.objects.get_or_create(
            school=school,
            defaults={
                "outflow_approval_threshold_usd": Decimal("500.00"),
                "outflow_approval_threshold_cdf": Decimal("1000000.00"),
            },
        )

        admin = self._admin()
        staff = self._staff(school, directions, year)
        students = self._students(school, directions, classes, year)
        teachers = [s for s in staff if s.staff_type == Staff.StaffType.TEACHER]

        self._assignments(teachers, classes, year)
        fee_items = self._fees(school, directions, classes, year)
        generate_debts_for_year(year)
        cash_boxes = self._cash_boxes(school, directions, staff)
        self._memberships(school, staff, cash_boxes)
        self._treasury(school, admin, cash_boxes, students, fee_items)
        self._payroll(school, admin, teachers)
        self._attendance(school, year, directions, staff, admin)
        promoter = next(s for s in staff if s.username == "promoteur")
        if school.owner_id != promoter.pk:
            school.owner = promoter
            school.save(update_fields=["owner", "updated_at"])

        self._report(school, year, staff, students, cash_boxes)

    # ------------------------------------------------------------------
    # Réinitialisation
    # ------------------------------------------------------------------

    def _reset(self):
        school = School.objects.filter(name=DEMO_SCHOOL).first()
        if not school:
            return

        self._validate_demo_accounts(school)
        demo_user_ids = list(
            Staff.objects.filter(school=school).values_list("pk", flat=True)
        ) + list(
            Student.objects.filter(school=school).values_list("pk", flat=True)
        )

        AttendanceCorrection.objects.filter(line__session__school=school).delete()
        AttendanceLine.objects.filter(session__school=school).delete()
        AttendanceSession.objects.filter(school=school).delete()

        PayslipLine.objects.filter(payslip__school=school).delete()
        Payslip.objects.filter(school=school).delete()
        SalaryAdvance.objects.filter(school=school).delete()
        SalaryContract.objects.filter(school=school).delete()

        Attachment.objects.filter(transaction__school=school).delete()
        Allocation.objects.filter(school=school).delete()
        Transaction.objects.filter(school=school).delete()
        CashClosure.objects.filter(school=school).delete()
        ExchangeRate.objects.filter(school=school).delete()
        ExpenseCategory.objects.filter(school=school).delete()
        CashBox.objects.filter(school=school).delete()

        StudentDebt.objects.filter(student__school=school).delete()
        Installment.objects.filter(fee_scale__fee_item__school=school).delete()
        FeeScale.objects.filter(fee_item__school=school).delete()
        FeeItem.objects.filter(school=school).delete()

        Assignment.objects.filter(staff__school=school).delete()
        StudentClassHistory.objects.filter(student__school=school).delete()
        Student.objects.filter(school=school).delete()
        Staff.objects.filter(school=school).delete()
        Class.objects.filter(direction__school=school).delete()
        Direction.objects.filter(school=school).delete()

        Subscription.objects.filter(school=school).delete()
        SchoolSettings.objects.filter(school=school).delete()
        SchoolYear.objects.filter(school=school).delete()
        school.delete()
        User.objects.filter(pk__in=demo_user_ids).delete()

    def _validate_demo_accounts(self, school):
        usernames = (
            [account[0] for account in STAFF_ACCOUNTS]
            + [account[0] for account in STUDENT_ACCOUNTS]
            + ["admin"]
        )
        for username in usernames:
            user = User.objects.filter(username=username).first()
            if user is None:
                continue
            if username == "admin":
                if (
                    user.email != "admin@cgascholar.local"
                    or not user.is_superuser
                    or user.role != User.Role.CGA_ADMIN
                ):
                    raise CommandError(
                        "Le compte « admin » existe déjà et n'est pas le compte "
                        "administrateur de démonstration attendu."
                    )
                continue

            belongs_to_demo_school = (
                Staff.objects.filter(pk=user.pk, school=school).exists()
                or Student.objects.filter(pk=user.pk, school=school).exists()
            )
            has_other_school_scope = (
                UserSchoolMembership.objects.filter(user=user)
                .exclude(school=school)
                .exists()
                or School.objects.filter(owner=user).exclude(pk=school.pk).exists()
            )
            if not belongs_to_demo_school or has_other_school_scope:
                raise CommandError(
                    f"Le compte « {username} » existe hors du périmètre sûr "
                    "des données de démonstration. Aucun compte n'a été modifié."
                )

    # ------------------------------------------------------------------
    # Constructeurs
    # ------------------------------------------------------------------

    def _roles(self):
        from core.rbac import sync_system_roles

        sync_system_roles(RoleDefinition)

    def _school(self):
        school, _ = School.objects.get_or_create(
            name=DEMO_SCHOOL,
            defaults={
                "legal_name": "École Démo CGA SARL",
                "address": "12 avenue de la Paix, Kinshasa",
                "phone": "+243 800 000 000",
                "active_currencies": ["USD", "CDF"],
            },
        )
        return school

    def _school_year(self, school):
        year, _ = SchoolYear.objects.get_or_create(
            school=school,
            name=DEMO_YEAR,
            defaults={
                "start_date": date(2026, 9, 1),
                "end_date": date(2027, 6, 30),
                "is_active": True,
            },
        )
        return year

    def _directions(self, school):
        result = {}
        for code, name in (
            (Direction.Code.PRIMARY, "Primaire"),
            (Direction.Code.SECONDARY, "Secondaire"),
        ):
            direction, _ = Direction.objects.get_or_create(
                school=school, code=code, defaults={"name": name}
            )
            result[code] = direction
        return result

    def _classes(self, directions):
        result = {}
        for name, code, level, option in CLASSES:
            klass, _ = Class.objects.get_or_create(
                direction=directions[code],
                name=name,
                defaults={"level": level, "option": option},
            )
            result[name] = klass
        return result

    def _subscription(self, school):
        features = []
        for code in ("ATTENDANCE", "FEES", "TREASURY", "PAYROLL"):
            feature, _ = Feature.objects.get_or_create(
                code=code, defaults={"name": code.title()}
            )
            features.append(feature)
        Plan.objects.get_or_create(
            code="ESSENTIEL",
            defaults={
                "name": "Forfait Essentiel",
                "price": Decimal("300.00"),
                "currency": "USD",
                "billing_cycle": "yearly",
                "max_students": 300,
                "sort_order": 1,
            },
        )
        plan, _ = Plan.objects.get_or_create(
            code="PRO",
            defaults={
                "name": "Forfait Pro",
                "price": Decimal("600.00"),
                "currency": "USD",
                "billing_cycle": "yearly",
                "sort_order": 2,
            },
        )
        plan.features.set(features)
        Subscription.objects.get_or_create(
            school=school,
            plan=plan,
            start_date=date(2026, 9, 1),
            defaults={"end_date": date(2027, 6, 30)},
        )

    def _admin(self):
        admin, _ = User.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@cgascholar.local",
                "first_name": "Admin",
                "last_name": "CGA",
                "role": User.Role.CGA_ADMIN,
                "is_staff": True,
                "is_superuser": True,
                "is_active": True,
            },
        )
        admin.set_password(PASSWORD)
        admin.is_active = True
        admin.is_staff = True
        admin.is_superuser = True
        admin.save()
        return admin

    def _staff(self, school, directions, year):
        result = []
        for username, first, last, role, staff_type, direction_code, employee_number in STAFF_ACCOUNTS:
            direction = directions.get(direction_code) if direction_code else None
            defaults = {
                "email": f"{username}@cgascholar.local",
                "first_name": first,
                "last_name": last,
                "role": role,
                "is_active": True,
                "employee_number": employee_number,
                "staff_type": staff_type,
                "school": school,
                "direction": direction,
                "hire_date": date(2025, 9, 1),
            }
            staff, _ = Staff.objects.get_or_create(username=username, defaults=defaults)
            for key, value in defaults.items():
                setattr(staff, key, value)
            staff.set_password(PASSWORD)
            staff.save()
            result.append(staff)
        return result

    def _students(self, school, directions, classes, year):
        result = []
        for username, first, last, matricule, class_name, direction_code, sexe in STUDENT_ACCOUNTS:
            defaults = {
                "email": f"{username}@cgascholar.local",
                "first_name": first,
                "last_name": last,
                "is_active": True,
                "matricule": matricule,
                "school": school,
                "sexe": sexe,
                "guardian_name": f"Parent de {first}",
                "guardian_phone": "+243 900 000 000",
            }
            student, _ = Student.objects.get_or_create(username=username, defaults=defaults)
            for key, value in defaults.items():
                setattr(student, key, value)
            student.set_password(PASSWORD)
            student.save()
            StudentClassHistory.objects.get_or_create(
                student=student,
                school_year=year,
                defaults={
                    "school_class": classes[class_name],
                    "start_date": date(2026, 9, 1),
                },
            )
            result.append(student)
        return result

    def _assignments(self, teachers, classes, year):
        mapping = [
            ("enseignant1", "1re Primaire", "Mathématiques"),
            ("enseignant1", "1re Primaire", "Français"),
            ("enseignant2", "1re Primaire", "Éveil scientifique"),
            ("enseignant3", "6e Secondaire", "Mathématiques"),
            ("enseignant3", "3e Commerciale", "Comptabilité"),
        ]
        by_username = {t.username: t for t in teachers}
        for username, class_name, subject in mapping:
            Assignment.objects.get_or_create(
                staff=by_username[username],
                school_class=classes[class_name],
                subject=subject,
                school_year=year,
            )

    def _fees(self, school, directions, classes, year):
        result = []
        for label, amount, currency in FEES:
            item, _ = FeeItem.objects.get_or_create(
                school=school, label=label, defaults={"is_active": True}
            )
            result.append(item)
            for class_name, klass in classes.items():
                scale, _ = FeeScale.objects.get_or_create(
                    fee_item=item,
                    school_class=klass,
                    school_year=year,
                    defaults={"amount": amount, "currency": currency},
                )
                for rank, due_date in enumerate(
                    (date(2026, 10, 15), date(2027, 1, 15), date(2027, 4, 15)), start=1
                ):
                    Installment.objects.get_or_create(
                        fee_scale=scale,
                        rank=rank,
                        defaults={
                            "due_date": due_date,
                            "amount": (amount / 3).quantize(Decimal("0.01")),
                        },
                    )
        label, amount, currency, direction_code, class_names = RESTRICTED_FEE
        rental, _ = FeeItem.objects.get_or_create(
            school=school,
            label=label,
            defaults={"is_active": True, "direction": directions[direction_code]},
        )
        rental.classes.set([classes[name] for name in class_names])
        for name in class_names:
            FeeScale.objects.get_or_create(
                fee_item=rental,
                school_class=classes[name],
                school_year=year,
                defaults={"amount": amount, "currency": currency},
            )
        result.append(rental)
        return result

    def _cash_boxes(self, school, directions, staff):
        by_username = {s.username: s for s in staff}
        result = {}
        for code, label, direction_code, cashier in (
            ("P", "Caisse Primaire", "PRIMARY", by_username["caissier"]),
            ("S", "Caisse Secondaire", "SECONDARY", by_username["caissier2"]),
        ):
            box, _ = CashBox.objects.get_or_create(
                school=school,
                code=code,
                defaults={
                    "label": label,
                    "direction": directions[direction_code],
                    "cashier": cashier,
                    "is_active": True,
                },
            )
            result[code] = box
        return result

    def _memberships(self, school, staff, cash_boxes):
        cash_boxes_by_username = {
            "caissier": cash_boxes["P"],
            "caissier2": cash_boxes["S"],
        }
        for member in staff:
            UserSchoolMembership.objects.update_or_create(
                user=member,
                school=school,
                defaults={
                    "role": member.role,
                    "direction": member.direction,
                    "cash_box": cash_boxes_by_username.get(member.username),
                    "is_primary": True,
                    "is_active": True,
                },
            )

    def _ensure_transaction(self, key, **kwargs):
        existing = Transaction.objects.filter(
            idempotency_key=key, school=kwargs["school"]
        ).first()
        if existing:
            return existing
        cash_box = kwargs["cash_box"]
        kwargs.setdefault("date", timezone.localdate())
        kwargs["idempotency_key"] = key
        kwargs["number"] = Transaction.allocate_number(
            cash_box, kwargs["type"], kwargs.get("date")
        )
        return Transaction.objects.create(**kwargs)

    def _treasury(self, school, admin, cash_boxes, students, fee_items):
        primary = cash_boxes["P"]
        secondary = cash_boxes["S"]
        by_username = {s.username: s for s in students}
        default_school_fee_rule(school)

        rate, _ = ExchangeRate.objects.get_or_create(
            school=school,
            date=date(2026, 10, 5),
            source_currency="USD",
            target_currency="CDF",
            defaults={"rate": Decimal("2800.000000"), "set_by": admin},
        )
        category, _ = ExpenseCategory.objects.get_or_create(
            school=school,
            label="Fournitures scolaires",
            defaults={"direction": primary.direction},
        )

        primary_payment = self._ensure_transaction(
            "seed-pay-eleve1",
            school=school,
            cash_box=primary,
            type=Transaction.Type.STUDENT_PAYMENT,
            date=date(2026, 10, 5),
            amount=Decimal("150.00"),
            currency="USD",
            method=Transaction.Method.CASH,
            reason="Paiement scolarité T1",
            student=by_username["eleve1"],
            fee_item=fee_items[0],
            status=Transaction.Status.POSTED,
            approved_by=admin,
            created_by=admin,
        )
        allocate_transaction(primary_payment, actor=admin)
        self._ensure_transaction(
            "seed-income-p",
            school=school,
            cash_box=primary,
            type=Transaction.Type.OTHER_INCOME,
            date=date(2026, 10, 6),
            amount=Decimal("50.00"),
            currency="USD",
            method=Transaction.Method.CASH,
            reason="Don d'un partenaire",
            status=Transaction.Status.POSTED,
            approved_by=admin,
            created_by=admin,
        )
        self._ensure_transaction(
            "seed-expense-p",
            school=school,
            cash_box=primary,
            type=Transaction.Type.EXPENSE,
            date=date(2026, 10, 7),
            amount=Decimal("20.00"),
            currency="USD",
            method=Transaction.Method.CASH,
            reason="Achat de craies",
            category=category,
            status=Transaction.Status.POSTED,
            approved_by=admin,
            created_by=admin,
        )
        secondary_payment = self._ensure_transaction(
            "seed-pay-eleve3",
            school=school,
            cash_box=secondary,
            type=Transaction.Type.STUDENT_PAYMENT,
            date=date(2026, 10, 8),
            amount=Decimal("100.00"),
            currency="USD",
            method=Transaction.Method.MOBILE_MONEY,
            reference="MM-20261008-001",
            reason="Paiement scolarité T1",
            student=by_username["eleve3"],
            fee_item=fee_items[0],
            status=Transaction.Status.POSTED,
            approved_by=admin,
            created_by=admin,
        )
        allocate_transaction(secondary_payment, actor=admin)

        for box in (primary, secondary):
            theoretical = box.balance("USD")
            CashClosure.objects.get_or_create(
                school=school,
                cash_box=box,
                date=date(2026, 10, 10),
                currency="USD",
                defaults={
                    "theoretical_balance": theoretical,
                    "counted_balance": theoretical,
                    "created_by": admin,
                },
            )

    def _payroll(self, school, admin, teachers):
        for index, teacher in enumerate(teachers, start=1):
            SalaryContract.objects.get_or_create(
                staff=teacher,
                start_date=date(2026, 9, 1),
                defaults={
                    "school": school,
                    "base_amount": Decimal("450.00") if index % 2 else Decimal("400.00"),
                    "currency": "USD",
                    "is_active": True,
                    "created_by": admin,
                },
            )
            payslip, created = Payslip.objects.get_or_create(
                staff=teacher,
                period=PAYSLIP_PERIOD,
                defaults={
                    "school": school,
                    "gross": Decimal("450.00") if index % 2 else Decimal("400.00"),
                    "currency": "USD",
                    "status": Payslip.Status.DRAFT,
                    "created_by": admin,
                },
            )
            if created:
                PayslipLine.objects.create(
                    payslip=payslip,
                    label="Prime de transport",
                    type=PayslipLine.LineType.EARNING,
                    amount=Decimal("20.00"),
                )

    def _attendance(self, school, year, directions, staff, admin):
        teachers = [s for s in staff if s.staff_type == Staff.StaffType.TEACHER]
        for direction_code, direction in directions.items():
            direction_teachers = [
                t for t in teachers
                if t.direction_id is None or t.direction_id == direction.id
            ]
            if not direction_teachers:
                continue
            days = []
            offset = 0
            while len(days) < 10:
                day = ATTENDANCE_START + timedelta(days=offset)
                offset += 1
                if day.weekday() >= 5:
                    continue
                days.append(day)
            for day_index, day in enumerate(days):
                session, created = AttendanceSession.objects.get_or_create(
                    school=school,
                    direction=direction,
                    date=day,
                    defaults={
                        "school_year": year,
                        "opened_by": admin,
                        "created_by": admin,
                    },
                )
                if created:
                    session.generate_lines()
                    for index, teacher in enumerate(direction_teachers):
                        status = STATUS_CYCLE[(day_index + index) % len(STATUS_CYCLE)]
                        AttendanceLine.objects.filter(
                            session=session, staff=teacher
                        ).update(
                            status=status,
                            arrival_time="08:15"
                            if status == AttendanceLine.Status.LATE
                            else None,
                        )

    def _report(self, school, year, staff, students, cash_boxes):
        counts = {
            "École": School.objects.filter(name=DEMO_SCHOOL).count(),
            "Année": SchoolYear.objects.filter(school=school).count(),
            "Personnel": Staff.objects.filter(school=school).count(),
            "Élèves": Student.objects.filter(school=school).count(),
            "Memberships": UserSchoolMembership.objects.filter(school=school).count(),
            "Sessions": AttendanceSession.objects.filter(school=school).count(),
            "Lignes": AttendanceLine.objects.filter(session__school=school).count(),
            "Rubriques de frais": FeeItem.objects.filter(school=school).count(),
            "Dettes": StudentDebt.objects.filter(student__school=school).count(),
            "Caisses": CashBox.objects.filter(school=school).count(),
            "Transactions": Transaction.objects.filter(school=school).count(),
            "Affectations financières": Allocation.objects.filter(school=school).count(),
            "Fiches de paie": Payslip.objects.filter(school=school).count(),
        }
        self.stdout.write(self.style.SUCCESS("Données de démonstration prêtes."))
        for label, value in counts.items():
            self.stdout.write(f"  - {label}: {value}")
        self.stdout.write("")
        self.stdout.write(f"Comptes (mot de passe: {PASSWORD}) :")
        self.stdout.write("  admin        -> Administrateur (cga_admin, superuser)")
        self.stdout.write("  promoteur    -> Promoteur (propriétaire de l'école)")
        self.stdout.write("  proviseur    -> Proviseur (supervisor)")
        self.stdout.write("  directeur    -> Directeur (director, direction Primaire)")
        self.stdout.write("  prefet       -> Préfet (prefect, sorties)")
        self.stdout.write("  caissier     -> Caissier / Percepteur (caisse Primaire)")
        self.stdout.write("  caissier2    -> Caissier / Percepteur (caisse Secondaire)")
        self.stdout.write("  comptable    -> Comptable (accountant)")
        self.stdout.write("  enseignant1  -> enseignant (Primaire)")
        self.stdout.write("  enseignant2  -> enseignant (toutes directions)")
        self.stdout.write("  enseignant3  -> enseignant (Secondaire)")
        self.stdout.write("  eleve1..eleve5 -> élèves")
