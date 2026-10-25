"""Helpers de portée multi-écoles pour les utilisateurs et le personnel."""


def is_superadmin(user):
    return bool(
        user
        and user.is_authenticated
        and (user.is_superuser or getattr(user, "role", None) == "cga_admin")
    )


def user_school_ids(user):
    """Toutes les écoles accessibles : école du profil Staff ou écoles possédées."""
    if not user or not user.is_authenticated:
        return []
    ids = set()
    direct = getattr(user, "school_id", None)
    if direct:
        ids.add(direct)

    from academic.models import Staff

    ids.update(
        Staff.objects.filter(pk=user.pk)
        .exclude(school_id=None)
        .values_list("school_id", flat=True)
    )

    from saas.models import School

    ids.update(
        School.objects.filter(owner_id=user.pk).values_list("id", flat=True)
    )
    return sorted(ids)


def scope_to_user_schools(queryset, user, field="school_id"):
    if is_superadmin(user):
        return queryset
    school_ids = user_school_ids(user)
    if not school_ids:
        return queryset.none()
    return queryset.filter(**{f"{field}__in": school_ids})


def user_can_access_school(user, school_id):
    if is_superadmin(user):
        return True
    try:
        return int(school_id) in set(user_school_ids(user))
    except (TypeError, ValueError):
        return False
