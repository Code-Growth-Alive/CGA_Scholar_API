from django.http import HttpResponse
from django.template.loader import render_to_string
from weasyprint import HTML

from .models import ReceiptNumber


def generate_receipt_number(prefix, model_class):
    """
    Génère un numéro de reçu unique.
    Ex: REC-2026-0001, ENT-2026-0001, DEP-2026-0001
    """
    from django.utils import timezone
    year = timezone.now().year

    receipt_obj, _ = ReceiptNumber.objects.get_or_create(
        prefix=prefix,
        year=year,
        defaults={"last_number": 0},
    )
    return receipt_obj.next_number()


def number_to_words(amount):
    """
    Convertit un montant en francs congolais en toutes lettres.
    """
    if amount == 0:
        return "zéro francs congolais"

    ones = [
        "", "un", "deux", "trois", "quatre", "cinq", "six", "sept",
        "huit", "neuf", "dix", "onze", "douze", "treize", "quatorze",
        "quinze", "seize", "dix-sept", "dix-huit", "dix-neuf",
    ]
    tens = [
        "", "", "vingt", "trente", "quarante", "cinquante",
        "soixante", "soixante-dix", "quatre-vingts", "quatre-vingt-dix",
    ]

    def _convert_chunk(n):
        if n == 0:
            return ""
        if n < 20:
            return ones[n]
        if n < 100:
            rest = n % 10
            return tens[n // 10] + ("-" + ones[rest] if rest else "")
        if n < 1000:
            rest = n % 100
            return ones[n // 100] + " cent" + (" " + _convert_chunk(rest) if rest else "")
        if n < 1_000_000:
            rest = n % 1000
            high = _convert_chunk(n // 1000)
            word = high + " mille"
            if rest:
                word += " " + _convert_chunk(rest)
            return word
        if n < 1_000_000_000:
            rest = n % 1_000_000
            high = _convert_chunk(n // 1_000_000)
            word = high + " million"
            if rest:
                word += " " + _convert_chunk(rest)
            return word
        return str(int(amount))

    int_part = int(amount)
    result = _convert_chunk(int_part)
    return result.capitalize() + " francs congolais"


def render_to_pdf(template_name, context):
    """Rend un template HTML et le convertit en PDF."""
    html_string = render_to_string(template_name, context)
    html = HTML(string=html_string)
    pdf = html.write_pdf()
    return HttpResponse(pdf, content_type="application/pdf")


def generate_payment_receipt_pdf(payment):
    """Génère le PDF d'un reçu de paiement."""
    context = {
        "payment": payment,
        "student": payment.student,
        "school": payment.cash_register.school,
        "cash_register": payment.cash_register,
        "amount_words": number_to_words(payment.amount),
    }
    return render_to_pdf("receipts/payment_receipt.html", context)


def generate_entry_receipt_pdf(entry):
    """Génère le PDF d'un bon d'entrée de caisse."""
    context = {
        "entry": entry,
        "school": entry.cash_register.school,
        "cash_register": entry.cash_register,
        "amount_words": number_to_words(entry.amount),
    }
    return render_to_pdf("receipts/entry_receipt.html", context)


def generate_expense_receipt_pdf(expense):
    """Génère le PDF d'un bon de sortie de caisse."""
    context = {
        "expense": expense,
        "school": expense.cash_register.school,
        "cash_register": expense.cash_register,
        "amount_words": number_to_words(expense.amount),
    }
    return render_to_pdf("receipts/expense_receipt.html", context)
