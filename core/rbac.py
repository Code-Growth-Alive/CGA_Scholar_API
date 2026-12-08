"""Contrôle d'accès par permissions.

Chaque rôle (type d'utilisateur) porte une liste de permissions issues du
catalogue ``PERMISSIONS``. Les rôles système sont créés à partir de
``DEFAULT_ROLE_PERMISSIONS`` (migration ``saas.0012`` et commande
``sync_roles``), puis l'administrateur peut les modifier ou créer des rôles
personnalisés via ``/api/roles/``.

Chaque établissement peut ensuite adapter un rôle (``/api/schools/{id}/roles/``) :
une définition propre à l'établissement remplace la définition globale pour
ses membres, et un établissement peut créer ses propres types d'utilisateurs.

Ordre de résolution : définition de l'établissement, puis définition globale,
puis valeurs par défaut du code. Tout membre du personnel de l'établissement
reçoit en outre ``REFERENCE_VIEW_PERMISSIONS`` (données de référence en lecture).
"""

from django.apps import apps

PLATFORM_ADMIN_ROLE = "cga_admin"

# ---------------------------------------------------------------------------
# Catalogue des permissions
# ---------------------------------------------------------------------------

PERMISSION_GROUPS = {
    "Établissement": {
        "school.view": "Consulter les informations de l'établissement",
        "school.edit": "Modifier les informations et l'identité visuelle (logo) de l'établissement",
        "settings.manage": "Gérer les paramètres généraux (seuils, répartition, documents)",
        "school_years.view": "Consulter les années scolaires",
        "school_years.manage": "Créer, modifier et activer les années scolaires",
        "subscriptions.view": "Consulter les abonnements de l'établissement",
        "audit.view": "Consulter le journal d'audit",
    },
    "Utilisateurs": {
        "users.view": "Consulter les comptes utilisateurs",
        "users.manage": "Créer, modifier, désactiver les comptes et réinitialiser les mots de passe",
        "roles.manage": "Gérer les types d'utilisateurs et leurs permissions",
    },
    "Scolarité": {
        "directions.view": "Consulter les directions (sections)",
        "directions.manage": "Gérer les directions (sections)",
        "classes.view": "Consulter les classes",
        "classes.manage": "Gérer les classes",
        "students.view": "Consulter les élèves et leur dossier",
        "students.manage": "Créer, modifier et supprimer des élèves",
        "enrollments.view": "Consulter les inscriptions et l'historique des classes",
        "enrollments.manage": "Inscrire, transférer ou promouvoir des élèves",
        "staff.view": "Consulter le personnel",
        "staff.manage": "Gérer le personnel",
        "assignments.view": "Consulter les affectations des enseignants",
        "assignments.manage": "Gérer les affectations des enseignants",
    },
    "Présences du personnel": {
        "attendance.view": "Consulter les présences et la ponctualité du personnel",
        "attendance.manage": "Ouvrir les séances et pointer les présences",
        "attendance.lock": "Valider (verrouiller) ou déverrouiller les séances journalières",
        "attendance.correct": "Enregistrer des corrections de présence",
    },
    "Frais scolaires": {
        "fees.view": "Consulter les rubriques et barèmes de frais",
        "fees.manage": "Configurer les rubriques, barèmes et échéances de frais",
        "debts.view": "Consulter les dettes et soldes des élèves",
        "debts.manage": "Créer ou modifier les dettes des élèves",
        "debts.discount": "Accorder des remises",
    },
    "Trésorerie": {
        "cashboxes.view": "Consulter les caisses",
        "cashboxes.manage": "Créer et configurer les caisses",
        "transactions.view": "Consulter toutes les opérations de caisse (entrées et sorties)",
        "finance.inflow": "Encaisser les entrées (paiements des élèves, autres recettes)",
        "finance.outflow": "Enregistrer les demandes de sortie (dépenses, décaissements)",
        "finance.disburse": "Effectuer la sortie d'argent des dépenses validées par le promoteur",
        "expense_categories.view": "Consulter les catégories de dépenses",
        "expense_categories.manage": "Gérer les catégories de dépenses",
        "exchange_rates.view": "Consulter les taux de change",
        "exchange_rates.manage": "Définir les taux de change",
        "cash_closures.manage": "Enregistrer les clôtures de caisse",
        "finance.reports": "Consulter les rapports financiers et la répartition des recettes",
        "approvals.decide": "Approuver ou rejeter les opérations sensibles et les décaissements",
    },
    "Paie": {
        "payroll.view": "Consulter la paie",
        "payroll.manage": "Gérer les contrats, avances et fiches de paie",
    },
    "Outils": {
        "bulk.import": "Importer des données en masse (CSV)",
        "sync.use": "Synchroniser des données hors ligne",
    },
}

PERMISSIONS = {
    code: label
    for group in PERMISSION_GROUPS.values()
    for code, label in group.items()
}
ALL_PERMISSIONS = frozenset(PERMISSIONS)

VIEW_PERMISSIONS = frozenset(code for code in PERMISSIONS if code.endswith(".view"))

# ---------------------------------------------------------------------------
# Rôles système et permissions par défaut
# ---------------------------------------------------------------------------

_ACADEMIC_VIEW = {
    "school.view", "school_years.view", "directions.view", "classes.view",
    "students.view", "enrollments.view", "staff.view", "assignments.view",
}
_FINANCE_LOOKUP = {
    "school.view", "school_years.view", "directions.view", "classes.view",
    "students.view", "enrollments.view", "exchange_rates.view",
    "fees.view", "debts.view", "cashboxes.view",
}

SYSTEM_ROLES = {
    "cga_admin": {
        "name": "Administrateur",
        "description": "Administrateur de la plateforme : accès complet.",
        "permissions": set(ALL_PERMISSIONS),
    },
    "promoter": {
        "name": "Promoteur",
        "description": (
            "Lecture globale de l'établissement, paramètres généraux, identité "
            "visuelle et approbation des opérations sensibles."
        ),
        "permissions": set(VIEW_PERMISSIONS) | {
            "school.edit", "settings.manage", "school_years.manage",
            "directions.manage", "classes.manage", "fees.manage", "debts.discount",
            "exchange_rates.manage", "expense_categories.manage", "cashboxes.manage",
            "approvals.decide", "finance.reports", "audit.view", "payroll.manage",
            "bulk.import", "sync.use",
        },
    },
    "supervisor": {
        "name": "Proviseur",
        "description": (
            "Lecture seule sur les comptes utilisateurs, suivi de la ponctualité "
            "du personnel et verrouillage des séances de présence journalières."
        ),
        "permissions": _ACADEMIC_VIEW | {
            "users.view", "attendance.view", "attendance.manage",
            "attendance.lock", "attendance.correct",
            "students.manage", "enrollments.manage", "assignments.manage", "sync.use",
        },
    },
    "director": {
        "name": "Directeur",
        "description": (
            "Lecture seule limitée à sa direction, avec la possibilité "
            "d'enregistrer des corrections de présence."
        ),
        "permissions": _ACADEMIC_VIEW | {"attendance.view", "attendance.correct"},
    },
    "prefect": {
        "name": "Préfet",
        "description": "Demandes de sortie (dépenses) soumises au promoteur avant décaissement par le percepteur.",
        "permissions": {
            "school.view", "school_years.view", "directions.view",
            "cashboxes.view", "exchange_rates.view", "finance.outflow",
            "expense_categories.view", "expense_categories.manage",
            "finance.reports",
        },
    },
    "cashier": {
        "name": "Caissier / Percepteur",
        "description": (
            "Perception des frais (entrées) et sortie d'argent des dépenses "
            "validées par le promoteur, sur sa caisse."
        ),
        "permissions": _FINANCE_LOOKUP | {
            "finance.inflow", "finance.disburse", "cash_closures.manage", "sync.use",
            "expense_categories.view",
        },
    },
    "accountant": {
        "name": "Comptable",
        "description": (
            "Consultation des élèves et des finances ; écritures limitées à la "
            "perception des frais (entrées)."
        ),
        "permissions": _FINANCE_LOOKUP | {
            "finance.inflow", "transactions.view", "cash_closures.manage",
            "expense_categories.view", "finance.reports", "payroll.view",
        },
    },
}

# Données de référence nécessaires à la plupart des écrans (établissement,
# années, sections, classes) : lecture accordée à tout membre du personnel de
# l'établissement, quel que soit son rôle. Aucune donnée financière (taux,
# catégories de dépenses, rubriques et barèmes de frais) : celles-ci restent
# attachées aux rôles financiers (« le directeur ne voit rien des finances »).
REFERENCE_VIEW_PERMISSIONS = frozenset({
    "school.view", "school_years.view", "directions.view", "classes.view",
})

# Permissions financières : jamais accordées au rôle Directeur.
FINANCE_PERMISSION_PREFIXES = (
    "fees.", "debts.", "exchange_rates.", "expense_categories.", "cashboxes.",
    "finance.", "transactions.", "cash_closures.", "payroll.",
)

DEFAULT_ROLE_PERMISSIONS = {
    code: frozenset(spec["permissions"]) for code, spec in SYSTEM_ROLES.items()
}


def _role_model():
    return apps.get_model("saas", "RoleDefinition")


def role_definition(code, school_id=None):
    """Définition effective d'un rôle : celle de l'établissement, sinon la globale."""
    if not code:
        return None
    queryset = _role_model().objects.filter(code=code)
    if school_id is not None:
        row = queryset.filter(school_id=school_id).first()
        if row is not None:
            return row
    return queryset.filter(school__isnull=True).first()


def role_label(code, school_id=None):
    """Libellé lisible d'un rôle (système ou personnalisé)."""
    if not code:
        return None
    row = role_definition(code, school_id)
    if row is not None and row.name:
        return row.name
    spec = SYSTEM_ROLES.get(code)
    return spec["name"] if spec else code


def role_permissions(code, school_id=None):
    """Permissions d'un rôle dans un établissement (base, puis valeurs par défaut)."""
    if not code:
        return frozenset()
    if code == PLATFORM_ADMIN_ROLE:
        return ALL_PERMISSIONS
    row = role_definition(code, school_id)
    if row is not None:
        if not row.is_active:
            return frozenset()
        return frozenset(row.permissions or []) & ALL_PERMISSIONS
    return DEFAULT_ROLE_PERMISSIONS.get(code, frozenset())


def user_permissions(user, school_id=None):
    """Permissions effectives d'un compte dans un établissement."""
    from .tenancy import effective_role, is_platform_admin

    if not user or not user.is_authenticated:
        return frozenset()
    if is_platform_admin(user):
        return ALL_PERMISSIONS
    role = effective_role(user, school_id)
    perms = role_permissions(role, school_id)
    if role or _is_staff_member(user, school_id):
        perms = perms | REFERENCE_VIEW_PERMISSIONS
    return frozenset(perms)


def _is_staff_member(user, school_id):
    memberships = getattr(user, "school_memberships", None)
    if memberships is None:
        return False
    queryset = memberships.filter(is_active=True)
    if school_id is not None:
        queryset = queryset.filter(school_id=school_id)
    return queryset.exists()


def sync_system_roles(role_model, reset=False):
    """Crée les rôles système manquants ; ``reset`` rétablit leurs permissions."""
    created = 0
    for code, spec in SYSTEM_ROLES.items():
        defaults = {
            "name": spec["name"],
            "description": spec["description"],
            "permissions": sorted(spec["permissions"]),
            "is_system": True,
            "is_active": True,
        }
        lookup = {"code": code}
        if any(field.name == "school" for field in role_model._meta.get_fields()):
            lookup["school"] = None  # migrations antérieures : champ absent
        role, was_created = role_model.objects.get_or_create(**lookup, defaults=defaults)
        created += int(was_created)
        if reset and not was_created:
            for field, value in defaults.items():
                setattr(role, field, value)
            role.save()
    return created


# ---------------------------------------------------------------------------
# Résolution pour une requête
# ---------------------------------------------------------------------------


def request_permissions(request):
    """Permissions effectives de l'utilisateur dans l'établissement actif (mise en cache)."""
    cached = getattr(request, "_cga_permissions", None)
    if cached is not None:
        return cached
    from .tenancy import is_platform_admin, resolve_active_school_id

    user = request.user
    if not user or not user.is_authenticated:
        perms = frozenset()
    elif is_platform_admin(user):
        perms = ALL_PERMISSIONS
    else:
        perms = user_permissions(user, resolve_active_school_id(request))
    request._cga_permissions = perms
    return perms


def has_permission(request, code):
    return code in request_permissions(request)


def active_membership(request):
    """Affiliation de l'utilisateur à l'établissement actif (ou None)."""
    if hasattr(request, "_cga_membership"):
        return request._cga_membership
    from .tenancy import is_platform_admin, resolve_active_school_id

    membership = None
    user = request.user
    if user and user.is_authenticated and not is_platform_admin(user):
        school_id = resolve_active_school_id(request)
        memberships = getattr(user, "school_memberships", None)
        if memberships is not None:
            queryset = memberships.filter(is_active=True)
            if school_id is not None:
                queryset = queryset.filter(school_id=school_id)
            membership = queryset.order_by("-is_primary", "pk").first()
    request._cga_membership = membership
    return membership


def scoped_direction_id(request):
    """Direction imposée par l'affiliation (périmètre d'un Directeur, par exemple)."""
    membership = active_membership(request)
    return getattr(membership, "direction_id", None)


def scoped_cash_box_id(request):
    """Caisse imposée par l'affiliation (Caissier / Percepteur)."""
    membership = active_membership(request)
    return getattr(membership, "cash_box_id", None)
