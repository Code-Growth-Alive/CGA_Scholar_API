"""Crée des données de démonstration pour tester les feuilles de présence.

Usage :
    python manage.py seed_attendance_demo [--reset]

Crée une école, une année scolaire, une direction, plusieurs enseignants et
plusieurs sessions journalières avec des lignes de présence (présent, absent,
en retard) réparties sur plusieurs semaines et mois. Idempotent par défaut :
les données existantes sont réutilisées.
"""
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction

from academic.models import Direction, Staff
from attendance.models import AttendanceLine, AttendanceSession
from saas.models import School, SchoolYear, User

TEACHERS = [
    ("t_kalala", "Kalala", "Joseph"),
    ("t_mbala", "Mbala", "Rose"),
    ("t_ngoy", "Ngoy", "Pierre"),
]
STATUS_CYCLE = [
    AttendanceLine.Status.PRESENT,
    AttendanceLine.Status.PRESENT,
    AttendanceLine.Status.ABSENT,
    AttendanceLine.Status.LATE,
    AttendanceLine.Status.PRESENT,
]


class Command(BaseCommand):
    help = "Crée des données de démonstration pour les feuilles de présence."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Supprime les présences existantes de l'école de démo avant de recréer.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            AttendanceLine.objects.all().delete()
            AttendanceSession.objects.all().delete()
            self.stdout.write("Présences supprimées.")

        school, _ = School.objects.get_or_create(
            name="École Démo CGA",
            defaults={"legal_name": "École Démo CGA", "active_currencies": ["USD", "CDF"]},
        )
        year, _ = SchoolYear.objects.get_or_create(
            school=school,
            name="2026-2027",
            defaults={
                "start_date": date(2026, 9, 1),
                "end_date": date(2027, 6, 30),
                "is_active": True,
            },
        )
        direction, _ = Direction.objects.get_or_create(
            school=school,
            code=Direction.Code.SECONDARY,
            defaults={"name": "Secondaire"},
        )

        supervisor, _ = User.objects.get_or_create(
            username="proviseur",
            defaults={"role": User.Role.SUPERVISOR, "is_active": True},
        )
        supervisor.set_password("password@2026")
        supervisor.save()

        teachers = []
        for username, last, first in TEACHERS:
            staff, created = Staff.objects.get_or_create(
                username=username,
                defaults={
                    "employee_number": f"E-{username[-4:].upper()}",
                    "staff_type": Staff.StaffType.TEACHER,
                    "school": school,
                    "direction": direction,
                    "first_name": first,
                    "last_name": last,
                },
            )
            if created:
                staff.set_password("password@2026")
                staff.save()
            teachers.append(staff)

        created_sessions = 0
        created_lines = 0
        start = date(2026, 9, 28)  # lundi, couvre sept./oct. sur 3 semaines
        for offset in range(15):  # 15 jours ouvrés
            day = start + timedelta(days=offset)
            if day.weekday() >= 5:  # ignore samedi/dimanche
                continue
            session, created = AttendanceSession.objects.get_or_create(
                school=school,
                direction=direction,
                date=day,
                defaults={
                    "school_year": year,
                    "opened_by": supervisor,
                    "created_by": supervisor,
                },
            )
            if created:
                created_sessions += 1
            for index, teacher in enumerate(teachers):
                line_status = STATUS_CYCLE[(offset + index) % len(STATUS_CYCLE)]
                line, line_created = AttendanceLine.objects.get_or_create(
                    session=session,
                    staff=teacher,
                    defaults={
                        "status": line_status,
                        "arrival_time": "08:15"
                        if line_status == AttendanceLine.Status.LATE
                        else None,
                    },
                )
                if line_created:
                    created_lines += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"École: {school.name} | Direction: {direction.name} | "
                f"Enseignants: {len(teachers)} | "
                f"Sessions créées: {created_sessions} | Lignes: {created_lines}"
            )
        )
        self.stdout.write(
            "Login: proviseur / password@2026  (rôle superviseur)\n"
            "Enseignants: t_kalala, t_mbala, t_ngoy / password@2026"
        )
