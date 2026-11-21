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
    AuditLog.objects.create(
        user=actor,
        school=school,
        action=action,
        entity=entity,
        entity_id=str(entity_id),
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
