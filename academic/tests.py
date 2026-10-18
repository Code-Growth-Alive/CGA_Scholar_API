from datetime import date

from django.db import IntegrityError
from django.test import TestCase

from saas.models import School, SchoolYear, User

from .models import Assignment, Class, Direction, Staff, Student, StudentClassHistory


class AcademicFixture(TestCase):
    def setUp(self):
        self.school = School.objects.create(name="L'Amitié")
        self.year = SchoolYear.objects.create(
            school=self.school, name="2026-2027",
            start_date=date(2026, 9, 1), end_date=date(2027, 6, 30), is_active=True,
        )
        self.direction = Direction.objects.create(
            school=self.school, code=Direction.Code.PRIMARY, name="Primary"
        )
        self.klass = Class.objects.create(name="5e", level="5", direction=self.direction)


class StudentTests(AcademicFixture):
    def test_matricule_auto_generated(self):
        s = Student.objects.create_user("kaleb", password="x", school=self.school)
        self.assertTrue(s.matricule.startswith("ELV-"))
        self.assertTrue(s.matricule[4:].startswith(str(date.today().year)))

    def test_class_history_unique_per_year(self):
        s = Student.objects.create_user("s1", password="x", school=self.school)
        StudentClassHistory.objects.create(
            student=s, school_class=self.klass, school_year=self.year,
            start_date=date(2026, 9, 1),
        )
        with self.assertRaises(IntegrityError):
            StudentClassHistory.objects.create(
                student=s, school_class=self.klass, school_year=self.year,
                start_date=date(2026, 9, 2),
            )


class AssignmentTests(AcademicFixture):
    def test_unique_staff_class_subject_year(self):
        staff = Staff.objects.create_user(
            "ens1", password="x", school=self.school,
            employee_number="T001", staff_type=Staff.StaffType.TEACHER,
        )
        Assignment.objects.create(
            staff=staff, school_class=self.klass, subject="Math", school_year=self.year,
        )
        with self.assertRaises(IntegrityError):
            Assignment.objects.create(
                staff=staff, school_class=self.klass, subject="Math", school_year=self.year,
            )

    def test_same_staff_other_subject_allowed(self):
        staff = Staff.objects.create_user(
            "ens2", password="x", school=self.school,
            employee_number="T002", staff_type=Staff.StaffType.TEACHER,
        )
        Assignment.objects.create(
            staff=staff, school_class=self.klass, subject="Math", school_year=self.year,
        )
        Assignment.objects.create(
            staff=staff, school_class=self.klass, subject="French", school_year=self.year,
        )
        self.assertEqual(Assignment.objects.count(), 2)


class DirectionTests(TestCase):
    def test_code_unique_per_school(self):
        s1 = School.objects.create(name="A")
        s2 = School.objects.create(name="B")
        Direction.objects.create(school=s1, code=Direction.Code.PRIMARY, name="P1")
        Direction.objects.create(school=s2, code=Direction.Code.PRIMARY, name="P2")
        self.assertEqual(Direction.objects.count(), 2)
