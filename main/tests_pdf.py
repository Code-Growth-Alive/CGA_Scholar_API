from decimal import Decimal

from django.test import TestCase
from rest_framework.test import APIClient

from academic.models import Direction, Student
from saas.models import School, SchoolSettings, User
from treasury.models import CashBox, Transaction


class PdfDocumentTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            "director-pdf", "secret123", role=User.Role.DIRECTOR
        )
        self.school = School.objects.create(
            name="École PDF",
            legal_name="Complexe Scolaire PDF",
            email="contact@example.test",
        )
        self.direction = Direction.objects.create(
            school=self.school,
            code=Direction.Code.PRIMARY,
            name="Primaire",
        )
        self.box = CashBox.objects.create(
            school=self.school,
            created_by=self.user,
            code="P",
            label="Caisse primaire",
            direction=self.direction,
        )
        self.transaction = Transaction.objects.create(
            school=self.school,
            created_by=self.user,
            cash_box=self.box,
            type=Transaction.Type.OTHER_INCOME,
            number="BIN-P-2026-000001",
            amount=Decimal("125.00"),
            currency="USD",
            reason="Test PDF",
        )
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def test_receipt_endpoint_rejects_non_student_payment(self):
        response = self.client.get(
            f"/api/transactions/{self.transaction.pk}/receipt.pdf/"
        )
        self.assertEqual(response.status_code, 409)

    def test_voucher_endpoint_returns_pdf_with_school_configuration(self):
        settings, _ = SchoolSettings.objects.get_or_create(school=self.school)
        settings.paper_size = "A4"
        settings.document_header = "Document officiel"
        settings.document_footer = "Conserver ce reçu"
        settings.save()

        response = self.client.get(
            f"/api/transactions/{self.transaction.pk}/voucher.pdf/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(response.content.startswith(b"%PDF"))

    def test_student_payment_receipt_returns_pdf(self):
        student = Student.objects.create_user(
            "student-pdf", "secret123", school=self.school,
            first_name="Élève", last_name="PDF",
        )
        transaction = Transaction.objects.create(
            school=self.school,
            created_by=self.user,
            cash_box=self.box,
            type=Transaction.Type.STUDENT_PAYMENT,
            number="REC-P-2026-000001",
            amount=Decimal("75.00"),
            currency="USD",
            student=student,
        )

        response = self.client.get(
            f"/api/transactions/{transaction.pk}/receipt.pdf/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(response.content.startswith(b"%PDF"))
