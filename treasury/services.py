from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction as db_transaction
from django.db.models import Case, F, Sum, When

from core.models import AuditLog
from saas.models import CURRENCY_CHOICES

from .models import Allocation, AllocationRule, AllocationRuleLine, CashBox, Transaction

CENTS = Decimal("0.01")
EXPENSE_TYPES = [
    Transaction.Type.EXPENSE,
    Transaction.Type.SALARY_PAYMENT,
    Transaction.Type.SALARY_ADVANCE,
]


def split_amount(amount, percents):
    """Répartit un montant sans perte ni doublon (le reste va à la dernière ligne)."""
    if not percents:
        return []
    total_percent = sum((Decimal(percent) for _, _, percent in percents), Decimal("0"))
    if total_percent <= 0:
        return []
    total_amount = Decimal(amount).quantize(CENTS)
    values = [
        (total_amount * Decimal(percent) / total_percent).quantize(
            CENTS, rounding=ROUND_HALF_UP
        )
        for _, _, percent in percents
    ]
    values[-1] += total_amount - sum(values)
    return [
        {"line": line, "bucket": bucket, "amount": value}
        for (line, bucket, _), value in zip(percents, values)
    ]


def _audit(actor, school, action, entity, entity_id, after):
    entity_repr = ""
    if entity == "Transaction":
        tx = Transaction.objects.filter(pk=entity_id).only("number", "type", "amount", "currency").first()
        entity_repr = str(tx) if tx else ""
    AuditLog.objects.create(
        user=actor,
        school=school,
        action=action,
        entity=entity,
        entity_id=str(entity_id),
        entity_repr=entity_repr[:255],
        after=after,
    )


def allocate_transaction(transaction, actor=None):
    """Affecte une recette comptabilisée selon la règle active de l'école."""
    if (
        transaction.status != Transaction.Status.POSTED
        or transaction.type not in Transaction.INFLOW_TYPES
    ):
        return []
    with db_transaction.atomic():
        existing = list(
            Allocation.objects.filter(source=transaction, is_reversal=False)
        )
        if existing:
            return existing
        candidates = list(
            AllocationRule.objects.filter(
                school_id=transaction.school_id, is_active=True
            ).prefetch_related("lines")
        )

        def score(rule):
            return (
                2 if rule.source_type == transaction.type else 0,
                1 if rule.cash_box_id == transaction.cash_box_id else 0,
            )

        candidates.sort(key=score, reverse=True)
        rule = next(
            (
                candidate
                for candidate in candidates
                if candidate.source_type == transaction.type
                or candidate.source_type is None
                or candidate.cash_box_id == transaction.cash_box_id
            ),
            None,
        )
        if rule is None:
            return []
        lines = [(line, line.bucket, line.percent) for line in rule.lines.all()]
        created = []
        for share in split_amount(transaction.amount, lines):
            created.append(
                Allocation.objects.create(
                    school=transaction.school,
                    source=transaction,
                    rule=rule,
                    line=share["line"],
                    bucket=share["bucket"],
                    amount=share["amount"],
                    currency=transaction.currency,
                    cash_box=transaction.cash_box,
                    created_by=actor,
                )
            )
        _audit(
            actor,
            transaction.school,
            "allocate",
            "Transaction",
            transaction.pk,
            {
                "rule": rule.code,
                "allocations": [
                    {"id": item.pk, "bucket": item.bucket, "amount": str(item.amount)}
                    for item in created
                ],
            },
        )
        return created


def reverse_allocations(transaction, reason, actor=None):
    """Extourne les affectations d'une transaction extournée, sans rien écraser."""
    with db_transaction.atomic():
        reversals = []
        for allocation in Allocation.objects.filter(
            source=transaction, is_reversal=False, status=Allocation.Status.POSTED
        ):
            if allocation.reversals.exists():
                continue
            reversals.append(
                Allocation.objects.create(
                    school=allocation.school,
                    source=transaction,
                    rule=allocation.rule,
                    line=allocation.line,
                    bucket=allocation.bucket,
                    amount=allocation.amount,
                    currency=allocation.currency,
                    cash_box=allocation.cash_box,
                    is_reversal=True,
                    reversal_of=allocation,
                    reason=reason,
                    created_by=actor,
                )
            )
            Allocation.objects.filter(pk=allocation.pk).update(
                status=Allocation.Status.REVERSED
            )
        if reversals:
            _audit(
                actor,
                transaction.school,
                "reverse_allocation",
                "Transaction",
                transaction.pk,
                {"reason": reason, "count": len(reversals)},
            )
        return reversals


def default_school_fee_rule(school):
    rule, _ = AllocationRule.objects.get_or_create(
        school=school,
        code=AllocationRule.Code.SCHOOL_FEES,
        defaults={
            "label": "Frais scolaires",
            "source_type": Transaction.Type.STUDENT_PAYMENT,
            "is_active": True,
        },
    )
    AllocationRuleLine.objects.get_or_create(
        rule=rule,
        bucket=AllocationRuleLine.Bucket.PERSONNEL,
        defaults={"percent": Decimal("60.00")},
    )
    AllocationRuleLine.objects.get_or_create(
        rule=rule,
        bucket=AllocationRuleLine.Bucket.OPERATIONS,
        defaults={"percent": Decimal("40.00")},
    )
    return rule


def _sum(queryset):
    return (queryset.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")).quantize(
        CENTS
    )


def _balances(school_ids, currency):
    boxes = CashBox.objects.filter(school_id__in=school_ids, is_active=True)
    total = sum((box.balance(currency) for box in boxes), Decimal("0.00"))
    return boxes, total.quantize(CENTS)


def revenue_allocation_report(school_ids, currency="USD"):
    """Tableau financier par catégorie, avec réconciliation."""
    currency = currency if currency in dict(CURRENCY_CHOICES) else "USD"
    school_ids = set(school_ids)
    scope = Transaction.objects.filter(
        school_id__in=school_ids, currency=currency, status=Transaction.Status.POSTED
    )
    rows = []
    rules = list(
        AllocationRule.objects.filter(school_id__in=school_ids, is_active=True)
        .select_related("cash_box", "school")
        .prefetch_related("lines")
    )
    for rule in rules:
        tx_types = [rule.source_type] if rule.source_type else list(Transaction.INFLOW_TYPES)
        sources = scope.filter(type__in=tx_types)
        if rule.cash_box_id:
            sources = sources.filter(cash_box=rule.cash_box)
        collected = _sum(sources)
        if rule.cash_box_id:
            accounts = [rule.cash_box]
        else:
            accounts = list(
                CashBox.objects.filter(school_id__in=school_ids, is_active=True)
            )
        account_ids = [box.pk for box in accounts]
        allocations = Allocation.objects.filter(
            school_id__in=school_ids,
            currency=currency,
            status=Allocation.Status.POSTED,
            source__type__in=tx_types,
            cash_box_id__in=account_ids,
        )
        allocated = {
            bucket: (
                allocations.filter(bucket=bucket).aggregate(
                    total=Sum(
                        Case(
                            When(is_reversal=True, then=-F("amount")),
                            default=F("amount"),
                        )
                    )
                )["total"]
                or Decimal("0.00")
            ).quantize(CENTS)
            for bucket in AllocationRuleLine.Bucket.values
        }
        spent = {
            bucket: _sum(
                scope.filter(
                    cash_box_id__in=account_ids,
                    allocation_bucket=bucket,
                    type__in=EXPENSE_TYPES,
                )
            )
            for bucket in AllocationRuleLine.Bucket.values
        }
        allocated_total = sum(allocated.values(), Decimal("0.00")).quantize(CENTS)
        spent_total = sum(spent.values(), Decimal("0.00")).quantize(CENTS)
        account_balance = sum(
            (box.balance(currency) for box in accounts), Decimal("0.00")
        ).quantize(CENTS)
        rows.append(
            {
                "code": rule.code,
                "name": rule.label,
                "school_ids": [rule.school_id],
                "account": ", ".join(box.label for box in accounts),
                "total_collected": collected,
                "allocated": allocated,
                "spent": spent,
                "remaining": {
                    bucket: (allocated[bucket] - spent[bucket]).quantize(CENTS)
                    for bucket in allocated
                },
                "unallocated": (collected - allocated_total).quantize(CENTS),
                "account_balance": account_balance,
                "unattributed_cash_movement": (
                    account_balance - collected + spent_total
                ).quantize(CENTS),
            }
        )
    for code, label, tx_type in (
        (
            AllocationRule.Code.OTHER_INCOME,
            "Autres recettes",
            Transaction.Type.OTHER_INCOME,
        ),
        (
            AllocationRule.Code.SCHOOL_FEES,
            "Frais scolaires",
            Transaction.Type.STUDENT_PAYMENT,
        ),
    ):
        if any(row["code"] == code for row in rows):
            continue
        matching = scope.filter(type=tx_type)
        if not matching.exists():
            continue
        collected = _sum(matching)
        _, cash_balance = _balances(school_ids, currency)
        zero = {bucket: Decimal("0.00") for bucket in AllocationRuleLine.Bucket.values}
        rows.append(
            {
                "code": code,
                "name": label,
                "school_ids": sorted(school_ids),
                "account": "Toutes les caisses de l'établissement",
                "total_collected": collected,
                "allocated": dict(zero),
                "spent": dict(zero),
                "remaining": dict(zero),
                "unallocated": collected,
                "account_balance": cash_balance,
                "unattributed_cash_movement": Decimal("0.00"),
            }
        )
    ledger_balance = sum((tx.signed_amount for tx in scope), Decimal("0.00")).quantize(
        CENTS
    )
    _, cash_balance = _balances(school_ids, currency)
    collected_total = sum((row["total_collected"] for row in rows), Decimal("0.00"))
    allocated_total = sum(
        (row["allocated"][bucket] for row in rows for bucket in row["allocated"]),
        Decimal("0.00"),
    ).quantize(CENTS)
    spent_total = sum(
        (row["spent"][bucket] for row in rows for bucket in row["spent"]),
        Decimal("0.00"),
    ).quantize(CENTS)
    return {
        "currency": currency,
        "rows": rows,
        "reconciliation": {
            "collected": collected_total,
            "allocated": allocated_total,
            "spent": spent_total,
            "ledger_balance": ledger_balance,
            "account_balance": cash_balance,
            "ledger_matches_accounts": ledger_balance == cash_balance,
            "allocation_within_collected": allocated_total <= collected_total,
        },
    }


OUTFLOW_TYPES = (
    Transaction.Type.EXPENSE,
    Transaction.Type.BANK_DEPOSIT,
    Transaction.Type.SALARY_PAYMENT,
    Transaction.Type.SALARY_ADVANCE,
)


def flow_permission(tx_type):
    """Permission requise pour enregistrer ce type d'opération."""
    return "finance.inflow" if tx_type in Transaction.INFLOW_TYPES else "finance.outflow"


def latest_rate(school_id, source, target, on_date=None):
    from .models import ExchangeRate

    queryset = ExchangeRate.objects.filter(
        school_id=school_id, source_currency=source, target_currency=target
    )
    if on_date is not None:
        queryset = queryset.filter(date__lte=on_date)
    return queryset.order_by("-date", "-id").first()


def outflow_threshold(school_id, currency, on_date=None):
    """Seuil d'approbation d'une sortie dans la devise donnée (None = aucun seuil).

    Le seuil CDF vaut le seuil USD converti au dernier taux USD→CDF lorsqu'il
    n'est pas défini explicitement.
    """
    from saas.models import SchoolSettings

    settings_row = SchoolSettings.objects.filter(school_id=school_id).first()
    usd = settings_row.outflow_approval_threshold_usd if settings_row else Decimal("500.00")
    cdf = settings_row.outflow_approval_threshold_cdf if settings_row else Decimal("0")
    if currency == "USD":
        return usd if usd and usd > 0 else None
    if cdf and cdf > 0:
        return cdf
    if usd and usd > 0:
        rate = latest_rate(school_id, "USD", "CDF", on_date)
        if rate is not None:
            return (usd * rate.rate).quantize(CENTS)
        inverse = latest_rate(school_id, "CDF", "USD", on_date)
        if inverse is not None and inverse.rate:
            return (usd / inverse.rate).quantize(CENTS)
    return None


def requires_outflow_approval(transaction):
    """Vrai si la sortie doit être validée par le promoteur avant décaissement.

    Mode « toujours » (par défaut) : toute sortie. Mode « seuil » : seulement
    au-delà du seuil de l'établissement.
    """
    from saas.models import SchoolSettings

    if transaction.type in Transaction.INFLOW_TYPES:
        return False
    mode = (
        SchoolSettings.objects.filter(school_id=transaction.school_id)
        .values_list("outflow_approval_mode", flat=True)
        .first()
    ) or SchoolSettings.OutflowApprovalMode.ALWAYS
    if mode == SchoolSettings.OutflowApprovalMode.ALWAYS:
        return True
    threshold = outflow_threshold(transaction.school_id, transaction.currency, transaction.date)
    return threshold is not None and transaction.amount > threshold


def check_cash_available(cash_box, currency, amount, method=Transaction.Method.CASH):
    """Refuse une sortie en espèces supérieure au solde de la caisse."""
    from rest_framework.exceptions import ValidationError as DRFValidationError

    if method != Transaction.Method.CASH:
        return
    available = cash_box.balance(currency)
    if amount > available:
        raise DRFValidationError(
            {"amount": (
                f"Solde insuffisant dans la caisse {cash_box.code} : "
                f"{available} {currency} disponibles pour une sortie de {amount} {currency}."
            )}
        )


def reverse_transaction(original, reason, actor):
    """Écriture inverse d'une transaction comptabilisée, avec extourne des affectations."""
    from django.core.exceptions import ValidationError
    from django.utils import timezone

    if not reason:
        raise ValidationError("Un motif est requis.")
    original.refresh_from_db()
    if original.status != Transaction.Status.POSTED:
        raise ValidationError("Seules les transactions comptabilisées peuvent être extournées.")
    if original.reversal_of_id:
        raise ValidationError("Une écriture d'extourne ne peut pas être extournée.")
    counter_type = (
        Transaction.Type.EXPENSE
        if original.type in Transaction.INFLOW_TYPES
        else Transaction.Type.OTHER_INCOME
    )
    with db_transaction.atomic():
        number = Transaction.allocate_number(original.cash_box, counter_type, original.date)
        reversal = Transaction.objects.create(
            school=original.school,
            created_by=actor,
            cash_box=original.cash_box,
            type=counter_type,
            number=number,
            date=original.date,
            amount=original.amount,
            currency=original.currency,
            method=original.method,
            reference=original.reference,
            reason=reason,
            student=original.student,
            fee_item=original.fee_item,
            category=original.category,
            allocation_bucket=original.allocation_bucket,
            status=Transaction.Status.POSTED,
            reversal_of=original,
            approved_by=actor,
            posted_at=timezone.now(),
        )
        Transaction.objects.filter(pk=original.pk).update(status=Transaction.Status.REVERSED)
        reverse_allocations(original, reason, actor=actor)
    _audit(actor, original.school, "reverse", "Transaction", reversal.pk, {
        "reversal_of": original.pk, "reason": reason,
    })
    return reversal
