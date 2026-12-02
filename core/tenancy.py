from django.apps import apps
from rest_framework.exceptions import PermissionDenied, ValidationError

ACTIVE_SCHOOL_SESSION_KEY = "cga_active_school_id"
ACTIVE_SCHOOL_YEAR_SESSION_KEY = "cga_active_school_year_id"
PLATFORM_ADMIN_ROLE = "cga_admin"
DIRECTOR_ROLE = "director"
PROMOTER_ROLE = "promoter"
OWNER_ROLES = (PROMOTER_ROLE, DIRECTOR_ROLE)


def _school_model():
    return apps.get_model("saas", "School")


def is_platform_admin(user):
    return bool(
        user
        and user.is_authenticated
        and (user.is_superuser or getattr(user, "role", None) == PLATFORM_ADMIN_ROLE)
    )


def accessible_school_ids(user):
    if not user or not user.is_authenticated:
        return set()
    if is_platform_admin(user):
        return None
    memberships = getattr(user, "school_memberships", None)
    if memberships is not None and memberships.exists():
        return set(
            memberships.filter(is_active=True).values_list("school_id", flat=True)
        )
    ids = set()
    for relation in ("staff", "student"):
        related = getattr(user, relation, None)
        school_id = getattr(related, "school_id", None)
        if school_id:
            ids.add(school_id)
    return ids


def _requested_school_id(request):
    sources = [request.headers.get("X-School-ID")]
    if hasattr(request, "query_params"):
        sources.append(request.query_params.get("active_school"))
    for value in sources:
        if value in (None, ""):
            continue
        try:
            return int(value)
        except (TypeError, ValueError):
            raise ValidationError({"school": "Identifiant d'établissement invalide."})
    return None


def _school_is_selectable(school_id, user):
    queryset = _school_model().objects.filter(pk=school_id)
    if not is_platform_admin(user):
        queryset = queryset.filter(is_active=True)
    return queryset.exists()


def resolve_active_school_id(request, required=False):
    if hasattr(request, "_cga_active_school_id"):
        active_school_id = request._cga_active_school_id
        if required and active_school_id is None:
            raise ValidationError(
                {"school": "L'établissement est obligatoire pour cette opération."}
            )
        return active_school_id

    user = request.user
    allowed_ids = accessible_school_ids(user)
    requested_id = _requested_school_id(request)
    active_school_id = None

    if requested_id is not None:
        if allowed_ids is not None and requested_id not in allowed_ids:
            raise PermissionDenied("Établissement non autorisé.")
        if not _school_is_selectable(requested_id, user):
            raise PermissionDenied("Établissement introuvable ou inactif.")
        active_school_id = requested_id
    elif hasattr(request, "session"):
        session_id = request.session.get(ACTIVE_SCHOOL_SESSION_KEY)
        try:
            session_id = int(session_id) if session_id is not None else None
        except (TypeError, ValueError):
            session_id = None
        if (
            session_id is not None
            and (allowed_ids is None or session_id in allowed_ids)
            and _school_is_selectable(session_id, user)
        ):
            active_school_id = session_id

    if active_school_id is None and user and user.is_authenticated:
        memberships = getattr(user, "school_memberships", None)
        if memberships is not None:
            primary = memberships.filter(
                is_active=True, is_primary=True
            ).order_by("pk").first()
            if primary and _school_is_selectable(primary.school_id, user):
                active_school_id = primary.school_id
        if active_school_id is None and allowed_ids is not None and len(allowed_ids) == 1:
            only_id = next(iter(allowed_ids))
            if _school_is_selectable(only_id, user):
                active_school_id = only_id

    if required and active_school_id is None:
        raise ValidationError(
            {"school": "L'établissement est obligatoire pour cette opération."}
        )

    request._cga_active_school_id = active_school_id
    request.active_school_id = active_school_id
    return active_school_id


def set_active_school(request, school):
    if hasattr(request, "session"):
        request.session[ACTIVE_SCHOOL_SESSION_KEY] = school.pk
    request._cga_active_school_id = school.pk
    request.active_school_id = school.pk


def clear_active_school(request):
    if hasattr(request, "session"):
        request.session.pop(ACTIVE_SCHOOL_SESSION_KEY, None)
    request._cga_active_school_id = None
    request.active_school_id = None


def effective_role(user, school_id=None):
    if not user or not user.is_authenticated:
        return None
    if user.is_superuser:
        return PLATFORM_ADMIN_ROLE
    role = getattr(user, "role", None)
    if role == PLATFORM_ADMIN_ROLE:
        return role
    if school_id is not None:
        memberships = getattr(user, "school_memberships", None)
        if memberships is not None:
            membership = memberships.filter(
                school_id=school_id, is_active=True
            ).first()
            if membership is not None and membership.role:
                return membership.role
    return role


def request_effective_role(request):
    return effective_role(request.user, resolve_active_school_id(request))


def is_school_owner(user, school_id):
    if is_platform_admin(user) or not user or not user.is_authenticated:
        return is_platform_admin(user)
    if school_id is None:
        return False
    if effective_role(user, int(school_id)) not in OWNER_ROLES:
        return False
    return _school_model().objects.filter(pk=school_id, owner_id=user.pk).exists()


# ---------------------------------------------------------------------------
# Année scolaire de travail
# ---------------------------------------------------------------------------


def _school_year_model():
    return apps.get_model("saas", "SchoolYear")


def _accessible_years(request):
    queryset = _school_year_model().objects.all()
    allowed = accessible_school_ids(request.user)
    if allowed is not None:
        queryset = queryset.filter(school_id__in=allowed)
    school_id = resolve_active_school_id(request)
    if school_id is not None:
        queryset = queryset.filter(school_id=school_id)
    return queryset


def _lookup_school_year(request, value):
    if value in (None, ""):
        return None
    queryset = _accessible_years(request)
    if str(value).lower() == "active":
        return queryset.filter(is_active=True).order_by("-start_date").first()
    try:
        pk = int(value)
    except (TypeError, ValueError):
        raise ValidationError({"school_year": "Identifiant d'année scolaire invalide."})
    year = queryset.filter(pk=pk).first()
    if year is None:
        raise PermissionDenied("Année scolaire introuvable ou non autorisée.")
    return year


def resolve_school_year(request, include_session=True, explicit_only=False):
    """Année scolaire choisie : paramètre ``school_year``, en-tête ``X-School-Year-ID``
    ou année mémorisée dans la session (``/me/active-school-year/``)."""
    if hasattr(request, "query_params"):
        value = request.query_params.get("school_year")
        if value not in (None, ""):
            return _lookup_school_year(request, value)
    if explicit_only:
        return None
    header = request.headers.get("X-School-Year-ID")
    if header not in (None, ""):
        return _lookup_school_year(request, header)
    if include_session and hasattr(request, "session"):
        session_value = request.session.get(ACTIVE_SCHOOL_YEAR_SESSION_KEY)
        if session_value is not None:
            year = _accessible_years(request).filter(pk=session_value).first()
            if year is not None:
                return year
    return None


def set_active_school_year(request, year):
    if hasattr(request, "session"):
        request.session[ACTIVE_SCHOOL_YEAR_SESSION_KEY] = year.pk


def clear_active_school_year(request):
    if hasattr(request, "session"):
        request.session.pop(ACTIVE_SCHOOL_YEAR_SESSION_KEY, None)
