import re
from datetime import date

from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from academic.models import Direction, Staff
from saas.models import School, SchoolYear, User

from .models import (
    AttendanceLine,
    AttendancePeriod,
    AttendanceSession,
    attendance_rate,
    build_attendance_report,
)


class AttendanceFixture(TestCase):
    def setUp(self):
        self.school = School.objects.create(name="L'Amitié")
        self.user = Staff.objects.create_user(
            "sup", password="x", role=User.Role.SUPERVISOR,
            school=self.school, employee_number="E0",
            staff_type=Staff.StaffType.ADMIN,
        )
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


class ReportTests(AttendanceFixture):
    def _line(self, day, staff, line_status):
        session, _ = AttendanceSession.objects.get_or_create(
            school=self.school, direction=self.direction, date=day,
            defaults={
                "created_by": self.user, "opened_by": self.user,
                "school_year": self.year,
            },
        )
        return AttendanceLine.objects.create(
            session=session, staff=staff, status=line_status,
            arrival_time="08:15" if line_status == AttendanceLine.Status.LATE else None,
        )

    def test_build_report_groups_by_day(self):
        self._line(date(2026, 10, 5), self.teacher, AttendanceLine.Status.PRESENT)
        self._line(date(2026, 10, 6), self.teacher, AttendanceLine.Status.LATE)
        report = build_attendance_report(
            AttendanceLine.objects.all(), period=AttendancePeriod.DAY
        )
        self.assertEqual(len(report), 2)
        entry = report[0]["staff"][0]
        self.assertEqual(entry["total"], 1)
        self.assertAlmostEqual(entry["rate"], 1.0)

    def test_build_report_groups_by_week(self):
        self._line(date(2026, 10, 5), self.teacher, AttendanceLine.Status.PRESENT)  # Mon
        self._line(date(2026, 10, 6), self.teacher, AttendanceLine.Status.ABSENT)   # Tue
        self._line(date(2026, 10, 12), self.teacher, AttendanceLine.Status.PRESENT)  # next Mon
        report = build_attendance_report(
            AttendanceLine.objects.all(), period=AttendancePeriod.WEEK
        )
        self.assertEqual(len(report), 2)
        week1 = report[0]
        self.assertEqual(week1["period"], "2026-W41")
        entry = week1["staff"][0]
        self.assertEqual((entry["present"], entry["absent"]), (1, 1))
        self.assertAlmostEqual(entry["rate"], 0.5)

    def test_build_report_groups_by_month_and_filters_staff(self):
        other = Staff.objects.create_user(
            "t9", password="x", school=self.school,
            employee_number="E9", staff_type=Staff.StaffType.TEACHER,
        )
        self._line(date(2026, 10, 5), self.teacher, AttendanceLine.Status.PRESENT)
        self._line(date(2026, 11, 5), self.teacher, AttendanceLine.Status.ABSENT)
        self._line(date(2026, 10, 5), other, AttendanceLine.Status.ABSENT)
        report = build_attendance_report(
            AttendanceLine.objects.all(),
            period=AttendancePeriod.MONTH,
            staff=self.teacher.id,
        )
        self.assertEqual([b["period"] for b in report], ["2026-10", "2026-11"])
        self.assertTrue(all(len(b["staff"]) == 1 for b in report))


@override_settings(BIOMETRIC_DEMO_MODE=True)
class FingerprintApiTests(AttendanceFixture):
    def setUp(self):
        super().setUp()
        import json
        from rest_framework.test import APIClient

        from .models import FingerprintTemplate

        self.hash = "abc123def456"
        self.template = FingerprintTemplate.objects.create(
            school=self.school,
            staff=self.teacher,
            template_data=json.dumps({"hash": self.hash}),
            image_hash=self.hash,
            algorithm=FingerprintTemplate.Algorithm.BUILTIN,
            is_primary=True,
        )
        self.api = APIClient()
        resp = self.api.post(
            "/api/auth/login/", {"username": "sup", "password": "x"}, format="json"
        )
        self.api.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.data['access']}")

    def test_match_returns_staff_not_template_id(self):
        import json

        resp = self.api.post(
            "/api/attendance/fingerprints/match/",
            {"probe": json.dumps({"hash": self.hash})},
            format="json",
        )
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertTrue(resp.data["match"])
        self.assertEqual(resp.data["staff_id"], self.teacher.id)

    def test_match_unknown_probe(self):
        resp = self.api.post(
            "/api/attendance/fingerprints/match/",
            {"probe": '{"hash": "inconnu"}'},
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(resp.data["match"])

    def test_extract_requires_image(self):
        resp = self.api.post("/api/attendance/fingerprints/extract/", {}, format="json")
        self.assertEqual(resp.status_code, 400)
