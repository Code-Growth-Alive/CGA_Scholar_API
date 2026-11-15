from pathlib import Path

from django.conf import settings as django_settings
from django.utils.html import escape


PAPER_DIMENSIONS = {
    "A4": ("210mm", "297mm"),
    "A5": ("148mm", "210mm"),
    "THERMAL_58": ("58mm", "auto"),
    "THERMAL_80": ("80mm", "auto"),
}


def _paper_css(school_settings):
    paper_size = school_settings.paper_size
    width, height = PAPER_DIMENSIONS.get(
        paper_size,
        (
            f"{school_settings.paper_width_mm}mm",
            f"{school_settings.paper_height_mm}mm"
            if school_settings.paper_height_mm
            else "auto",
        ),
    )
    margin = "4mm" if paper_size.startswith("THERMAL") else "12mm"
    size = width if height == "auto" else f"{width} {height}"
    return f"@page {{ size: {size}; margin: {margin}; }}"


def render_pdf(*, title, body_html, school, school_settings):
    """Render a document with the school's paper and header configuration."""
    try:
        from weasyprint import HTML
    except ImportError as exc:
        raise RuntimeError(
            "La génération PDF nécessite la dépendance WeasyPrint."
        ) from exc

    logo = ""
    if school_settings.show_logo_on_documents and school.logo:
        try:
            logo = (
                f'<img class="school-logo" src="{Path(school.logo.path).as_uri()}" '
                f'alt="{escape(school.name)}">'
            )
        except (AttributeError, ValueError):
            logo = ""

    contact = " · ".join(
        value for value in (school.address, school.phone, school.email) if value
    )
    header = school_settings.document_header or ""
    footer = school_settings.document_footer or ""
    html = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>{escape(title)}</title>
<style>
{_paper_css(school_settings)}
* {{ box-sizing: border-box; }}
body {{ font-family: Arial, sans-serif; color: #17202a; font-size: 10pt; margin: 0; }}
.school-header {{ text-align: center; border-bottom: 1px solid #444;
  padding-bottom: 6px; margin-bottom: 10px; }}
.school-logo {{ max-width: 28mm; max-height: 20mm; object-fit: contain; }}
.school-name {{ font-size: 14pt; font-weight: bold; }}
.school-contact, .document-meta, .document-footer {{ font-size: 8pt; }}
h1 {{ font-size: 14pt; text-align: center; margin: 8px 0; }}
h2 {{ font-size: 11pt; margin: 10px 0 4px; }}
table {{ width: 100%; border-collapse: collapse; margin: 6px 0; }}
th, td {{ border: 1px solid #bbb; padding: 4px; text-align: left; }}
th {{ background: #eee; }}
.amount {{ text-align: right; white-space: nowrap; }}
.document-footer {{ border-top: 1px solid #444; margin-top: 12px; padding-top: 5px;
  text-align: center; }}
</style>
</head>
<body>
<header class="school-header">
  {logo}
  <div class="school-name">{escape(school.legal_name or school.name)}</div>
  {f'<div>{escape(school.name)}</div>' if school.legal_name else ''}
  {f'<div class="school-contact">{escape(contact)}</div>' if contact else ''}
  {f'<div class="document-meta">{escape(header)}</div>' if header else ''}
</header>
{body_html}
{f'<footer class="document-footer">{escape(footer)}</footer>' if footer else ''}
</body>
</html>"""
    return HTML(string=html, base_url=str(django_settings.BASE_DIR)).write_pdf()


def html_table(headers, rows):
    header_html = "".join(f"<th>{escape(str(header))}</th>" for header in headers)
    row_html = "".join(
        "<tr>" + "".join(f"<td>{escape(str(value))}</td>" for value in row) + "</tr>"
        for row in rows
    )
    return f"<table><thead><tr>{header_html}</tr></thead><tbody>{row_html}</tbody></table>"


def request_school(request):
    user = request.user
    if not user.is_authenticated:
        return None
    memberships = getattr(user, "school_memberships", None)
    if memberships is not None:
        primary = memberships.filter(is_primary=True).select_related("school").first()
        if primary:
            return primary.school
        first = memberships.select_related("school").first()
        if first:
            return first.school
    for relation in ("staff", "student"):
        related = getattr(user, relation, None)
        if related is not None:
            return related.school
    if user.is_superuser or getattr(user, "role", None) == "cga_admin":
        from saas.models import School

        return School.objects.order_by("id").first()
    return None
