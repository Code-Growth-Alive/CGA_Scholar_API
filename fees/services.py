from .models import FeeScale, StudentDebt


def generate_debts_for_year(school_year):
    """Crée une dette par élève inscrit et par rubrique de frais de sa classe.

    Idempotente : les lignes (élève, rubrique, année) existantes sont laissées
    intactes. Retourne le nombre de dettes nouvellement créées.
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
