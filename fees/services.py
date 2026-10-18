from .models import FeeScale, StudentDebt


def generate_debts_for_year(school_year):
    """Create one debt per enrolled student per fee item of their class.

    Idempotent: existing (student, fee_item, school_year) rows are left
    untouched. Returns the number of newly created debts.
    """
    from academic.models import StudentClassHistory

    enrollments = StudentClassHistory.objects.filter(
        school_year=school_year
    ).select_related("student", "school_class")

    created = 0
    for enrollment in enrollments:
        scales = FeeScale.objects.filter(
            school_year=school_year,
            school_class_id=enrollment.school_class_id,
        )
        for scale in scales:
            _, was_created = StudentDebt.objects.get_or_create(
                student_id=enrollment.student_id,
                fee_item_id=scale.fee_item_id,
                school_year=school_year,
                defaults={
                    "amount_due": scale.amount,
                    "currency": scale.currency,
                },
            )
            if was_created:
                created += 1
    return created
