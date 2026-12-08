from .models import FeeScale, StudentDebt


def _year_is_closed(school_year):
    from django.utils import timezone

    return school_year.end_date < timezone.localdate()


def _create_debt(student_id, scale):
    _, created = StudentDebt.objects.get_or_create(
        student_id=student_id,
        fee_item_id=scale.fee_item_id,
        school_year_id=scale.school_year_id,
        defaults={"amount_due": scale.amount, "currency": scale.currency},
    )
    return created


def generate_debts_for_year(school_year):
    """Crée une dette par élève inscrit et par rubrique de frais de sa classe.

    Idempotente : les lignes (élève, rubrique, année) existantes sont laissées
    intactes. Retourne le nombre de dettes nouvellement créées.
    """
    if _year_is_closed(school_year):
        raise ValueError("Une année scolaire clôturée ne peut plus générer de dettes.")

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
            created += int(_create_debt(enrollment.student_id, scale))
    return created


def generate_debts_for_scale(scale):
    """Dettes des élèves inscrits dans la classe d'un barème (création ou mise à jour).

    Corrige l'affichage d'un solde nul pour une rubrique nouvellement créée
    (ex. location de salle) : les élèves déjà inscrits reçoivent la dette
    immédiatement. Les dettes sans paiement suivent le nouveau montant.
    """
    if _year_is_closed(scale.school_year):
        return 0
    from academic.models import StudentClassHistory

    created = 0
    student_ids = StudentClassHistory.objects.filter(
        school_year_id=scale.school_year_id,
        school_class_id=scale.school_class_id,
        end_date__isnull=True,
    ).values_list("student_id", flat=True)
    for student_id in student_ids:
        created += int(_create_debt(student_id, scale))
    for debt in StudentDebt.objects.filter(
        fee_item_id=scale.fee_item_id,
        school_year_id=scale.school_year_id,
        student_id__in=list(student_ids),
    ):
        if debt.amount_due != scale.amount and debt.amount_paid == 0:
            debt.amount_due = scale.amount
            debt.currency = scale.currency
            debt.save(update_fields=["amount_due", "currency", "updated_at"])
    return created


def generate_debts_for_enrollment(enrollment):
    """Dettes d'un élève nouvellement inscrit, selon les barèmes de sa classe."""
    if _year_is_closed(enrollment.school_year):
        return 0
    created = 0
    for scale in FeeScale.objects.filter(
        school_year_id=enrollment.school_year_id,
        school_class_id=enrollment.school_class_id,
        fee_item__is_active=True,
    ):
        created += int(_create_debt(enrollment.student_id, scale))
    return created


def apply_discount(debt, amount, reason, actor):
    from decimal import Decimal, InvalidOperation

    from rest_framework import serializers

    if not reason:
        raise serializers.ValidationError({"discount_reason": ["Un motif est requis."]})
    previous_amount, previous_reason = debt.discount_amount, debt.discount_reason
    if amount is not None:
        try:
            value = Decimal(str(amount))
        except InvalidOperation:
            raise serializers.ValidationError({"discount_amount": ["Montant invalide."]})
        if value < 0 or value > debt.amount_due:
            raise serializers.ValidationError(
                {"discount_amount": ["La remise doit être comprise entre 0 et le montant dû."]}
            )
        debt.discount_amount = value
    before = {
        "discount_amount": str(previous_amount),
        "discount_reason": previous_reason,
    }
    debt.discount_reason = reason
    debt.discount_approved_by = actor
    debt.save()
    from core.views import record_audit

    record_audit(
        user=actor,
        action="discount",
        instance=debt,
        school=debt.school_year.school,
        before=before,
        after={
            "discount_amount": str(debt.discount_amount),
            "discount_reason": reason,
            "net_due": str(debt.net_due),
            "currency": debt.currency,
        },
    )
    return debt
