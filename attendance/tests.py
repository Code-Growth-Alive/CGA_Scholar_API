import re
from datetime import date

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from academic.models import Direction, Staff
from saas.models import School, SchoolYear, User

from .models import (
    AttendanceLine,
    AttendanceSession,
    attendance_rate,
)


class AttendanceFixture(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("sup", password="x", role=User.Role.SUPERVISOR)
        self.school = School.objects.create(name="L'Amitié")
        self.year = SchoolYear.objects.create(
            school=self.school, name="2026-2027",
            start_date=date(2026, 9, 1), end_date=date(2027, 6, 30), is_active=True,
        )
        self.direction = Direction.objects.create(
            school=self.school, code=Direction.Code.SECONDARY, name="Secondary"
        )
        self.teacher = Staff.objects.create_user(
            "t1", password="x", school=self.school,
            employee_number="E1", staff_type=Staff.StaffType.TEACHER,
        )
        self.teacher.direction = self.direction
        self.teacher.save()
        self.session = AttendanceSession.objects.create(
            school=self.school, created_by=self.user, opened_by=self.user,
            direction=self.direction, school_year=self.year,
        )


class SessionTests(AttendanceFixture):
    def test_unique_session_per_direction_per_day(self):
        from django.db import IntegrityError

        with self.assertRaises(IntegrityError):
            AttendanceSession.objects.create(
                school=self.school, created_by=self.user,
                direction=self.direction, school_year=self.year,
                date=self.session.date,
            )

    def test_generate_lines_creates_teachers(self):
        self.session.generate_lines()
        self.assertEqual(self.session.lines.count(), 1)
        self.assertEqual(self.session.lines.first().staff, self.teacher)

    def test_generate_lines_skips_inactive(self):
        self.teacher.is_active = False
        self.teacher.save()
        self.session.generate_lines()
        self.assertEqual(self.session.lines.count(), 0)

    def test_validate_locks_and_unlock_reopens(self):
        self.session.validate(self.user)
        self.assertTrue(self.session.is_locked)
        with self.assertRaisesRegex(
            ValidationError,
            re.escape("La séance est déjà validée."),
        ):
            self.session.validate(self.user)
        self.session.unlock(self.user)
        self.assertFalse(self.session.is_locked)
        with self.assertRaisesRegex(
            ValidationError,
            re.escape("La séance n'est pas validée."),
        ):
            self.session.unlock(self.user)

    def test_late_requires_arrival_time(self):
        line = AttendanceLine(
            session=self.session, staff=self.teacher,
            status=AttendanceLine.Status.LATE,
        )
        with self.assertRaisesRegex(
            ValidationError,
            re.escape("Le champ arrival_time est requis lorsque le statut est LATE."),
        ):
            line.clean()

    def test_line_clean_rejects_edit_on_locked_session(self):
        self.session.validate(self.user)
        line = self.session.lines.first() or AttendanceLine.objects.create(
            session=self.session, staff=self.teacher
        )
        self.session.refresh_from_db()
        line.session = self.session
        line.status = AttendanceLine.Status.PRESENT
        with self.assertRaisesRegex(
            ValidationError,
            re.escape(
                "La séance est validée ; utilisez une correction de présence à la place."
            ),
        ):
            line.clean()

    def test_attendance_rate(self):
        t2 = Staff.objects.create_user(
            "t2", password="x", school=self.school,
            employee_number="E2", staff_type=Staff.StaffType.TEACHER,
        )
        AttendanceLine.objects.create(
            session=self.session, staff=self.teacher,
            status=AttendanceLine.Status.PRESENT,
        )
        AttendanceLine.objects.create(
            session=self.session, staff=t2, status=AttendanceLine.Status.ABSENT,
        )
        self.assertAlmostEqual(attendance_rate(AttendanceLine.objects.all()), 0.5)
