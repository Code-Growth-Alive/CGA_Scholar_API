from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .models import ApprovalRequest, AuditLog


AUDIT_ACTION_LABELS = {
    "create": "Création",
    "update": "Modification",
    "delete": "Suppression",
    "activate": "Activation",
    "deactivate": "Désactivation",
    "approve": "Validation",
    "reject": "Rejet",
    "disburse": "Décaissement",
    "reverse": "Extourne",
    "allocate": "Affectation des recettes",
    "reverse_allocation": "Extourne d'affectation",
    "discount": "Remise",
    "lock": "Verrouillage",
    "unlock": "Déverrouillage",
    "login": "Connexion",
    "reset_password": "Réinitialisation du mot de passe",
    "setup": "Configuration initiale",
    "owner_change": "Changement de responsable",
    "configure_scales": "Configuration des barèmes",
    "copy_fee_scales": "Copie des barèmes",
    "role_create": "Création de rôle",
    "role_update": "Modification de rôle",
    "role_reset": "Réinitialisation de rôle",
    "role_delete": "Suppression de rôle",
    "approval_requested": "Demande d'approbation",
    "approval_approved": "Demande approuvée",
    "approval_rejected": "Demande rejetée",
    "approval_failed": "Demande en échec",
    "approval_cancelled": "Demande annulée",
}

AUDIT_ENTITY_LABELS = {
    "School": "Établissement",
    "SchoolSettings": "Règles de l'école",
    "SchoolYear": "Année scolaire",
    "Subscription": "Abonnement",
    "User": "Compte",
    "UserSchoolMembership": "Accès à l'établissement",
    "RoleDefinition": "Rôle",
    "Direction": "Section",
    "Class": "Classe",
    "Staff": "Personnel",
    "Student": "Élève",
    "StudentClassHistory": "Inscription",
    "Assignment": "Affectation d'enseignant",
    "FeeItem": "Rubrique de frais",
    "FeeScale": "Barème",
    "Installment": "Échéance",
    "StudentDebt": "Dette de l'élève",
    "CashBox": "Caisse",
    "ExpenseCategory": "Catégorie de dépense",
    "ExchangeRate": "Taux de change",
    "Transaction": "Opération de caisse",
    "AllocationRule": "Règle d'affectation",
    "CashClosure": "Clôture de caisse",
    "AttendanceSession": "Séance de présence",
    "AttendanceCorrection": "Correction de présence",
    "Payslip": "Fiche de paie",
}


def _person(user):
    if user is None:
        return None
    return user.get_full_name() or user.username


def _plain(value):
    """Valeur lisible (jamais d'objet imbriqué brut côté interface)."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return "oui" if value else "non"
    if isinstance(value, dict):
        return ", ".join(f"{key} : {_plain(item)}" for key, item in value.items())
    if isinstance(value, (list, tuple)):
        return ", ".join(_plain(item) for item in value)
    return str(value)


class AuditLogSerializer(serializers.ModelSerializer):
    user_name = serializers.SerializerMethodField()
    school_name = serializers.SerializerMethodField()
    action_display = serializers.SerializerMethodField()
    entity_display = serializers.SerializerMethodField()
    summary = serializers.SerializerMethodField()
    changes = serializers.SerializerMethodField()

    class Meta:
        model = AuditLog
        fields = [
            "id", "user", "user_name", "school", "school_name", "action",
            "action_display", "entity", "entity_display", "entity_id", "entity_repr",
            "summary", "changes", "before", "after", "ip", "timestamp",
        ]

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_user_name(self, obj):
        return _person(obj.user)

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_school_name(self, obj):
        return obj.school.name if obj.school_id and obj.school else None

    def get_action_display(self, obj) -> str:
        return AUDIT_ACTION_LABELS.get(obj.action, obj.action.replace("_", " ").capitalize())

    def get_entity_display(self, obj) -> str:
        name = obj.entity.split(".")[-1]
        return AUDIT_ENTITY_LABELS.get(name, name)

    def get_summary(self, obj) -> str:
        """Phrase lisible : « Modification — Classe « 6e A » »."""
        target = obj.entity_repr or f"n° {obj.entity_id}"
        return f"{self.get_action_display(obj)} — {self.get_entity_display(obj)} « {target} »"

    @extend_schema_field(
        serializers.ListField(child=serializers.DictField(child=serializers.CharField()))
    )
    def get_changes(self, obj):
        """Champs modifiés, en texte : [{field, before, after}]."""
        before = obj.before if isinstance(obj.before, dict) else {}
        after = obj.after if isinstance(obj.after, dict) else {}
        rows = []
        for key in list(dict.fromkeys([*after.keys(), *before.keys()])):
            if key in ("id", "created_at", "updated_at", "created_by"):
                continue
            old, new = before.get(key), after.get(key)
            if before and old == new:
                continue
            rows.append({"field": key, "before": _plain(old), "after": _plain(new)})
        return rows


class ApprovalRequestSerializer(serializers.ModelSerializer):
    action_display = serializers.CharField(source="get_action_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    requested_by_name = serializers.SerializerMethodField()
    decided_by_name = serializers.SerializerMethodField()

    class Meta:
        model = ApprovalRequest
        fields = [
            "id", "school", "action", "action_display", "entity", "entity_id",
            "entity_repr", "payload", "reason", "status", "status_display",
            "requested_by", "requested_by_name", "requested_at",
            "decided_by", "decided_by_name", "decided_at", "decision_note", "result",
        ]
        read_only_fields = fields

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_requested_by_name(self, obj):
        user = obj.requested_by
        return (user.get_full_name() or user.username) if user else None

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_decided_by_name(self, obj):
        user = obj.decided_by
        return (user.get_full_name() or user.username) if user else None


class ApprovalDecisionSerializer(serializers.Serializer):
    note = serializers.CharField(required=False, allow_blank=True, max_length=255)
