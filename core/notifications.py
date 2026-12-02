from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.db.models import Q
from django.template.loader import render_to_string

from core.tenancy import PLATFORM_ADMIN_ROLE, PROMOTER_ROLE

User = get_user_model()

EVENT_SUBJECTS = {
    "registration": "Votre compte CGA Scholar a été créé",
    "account_locked": "Votre compte CGA Scholar est verrouillé",
    "password_reset": "Réinitialisation de votre mot de passe CGA Scholar",
    "password_changed": "Votre mot de passe CGA Scholar a été modifié",
    "admin_password_reset": "Votre mot de passe a été réinitialisé par un administrateur",
    "access_updated": "Vos accès CGA Scholar ont été modifiés",
    "membership_created": "Un accès à un établissement vous a été accordé",
    "membership_updated": "Votre accès à un établissement a été modifié",
    "membership_deleted": "Votre accès à un établissement a été révoqué",
    "owner_assigned": "Vous êtes propriétaire d'un établissement",
    "owner_unassigned": "La propriété d'un établissement vous a été retirée",
    "transaction_approved": "Une transaction a été approuvée",
    "transaction_rejected": "Une transaction a été rejetée",
    "transaction_reversed": "Une transaction a été extournée",
    "payslip_approved": "Votre fiche de paie a été approuvée",
    "payslip_paid": "Votre fiche de paie a été payée",
    "approval_requested": "Une opération attend votre approbation",
    "approval_decided": "Votre demande d'approbation a été traitée",
    "account_approved": "Votre compte CGA Scholar a été activé",
    "disbursement_ready": "Une sortie validée attend le décaissement",
    "transaction_disbursed": "Une sortie a été décaissée",
}


def _emails(users):
    return sorted(
        {
            user.email.strip().lower()
            for user in users
            if getattr(user, "email", None)
        }
    )


def notification_recipients(
    user=None,
    school=None,
    include_user=True,
    include_school=True,
    include_admins=True,
):
    selected = []
    if include_user and user is not None:
        selected.append(user)

    if school is not None and include_school:
        if school.owner_id and school.owner:
            selected.append(school.owner)
        selected.extend(
            User.objects.filter(is_active=True)
            .filter(
                Q(
                    school_memberships__school=school,
                    school_memberships__role=PROMOTER_ROLE,
                    school_memberships__is_active=True,
                )
                | Q(
                    role=PROMOTER_ROLE,
                    school_memberships__school=school,
                    school_memberships__is_active=True,
                    school_memberships__role__isnull=True,
                )
            )
            .distinct()
        )

    if include_admins:
        selected.extend(
            User.objects.filter(is_active=True, role=PLATFORM_ADMIN_ROLE)
        )
        selected.extend(User.objects.filter(is_active=True, is_superuser=True))

    return _emails(selected)


def send_notification(
    event,
    *,
    message,
    recipients=None,
    user=None,
    school=None,
    action_url=None,
    include_user=True,
    include_school=True,
    include_admins=True,
):
    subject = EVENT_SUBJECTS.get(event, "Notification CGA Scholar")
    addresses = (
        recipients
        if recipients is not None
        else notification_recipients(
            user=user,
            school=school,
            include_user=include_user,
            include_school=include_school,
            include_admins=include_admins,
        )
    )
    if not addresses:
        return 0

    context = {
        "subject": subject,
        "message": message,
        "school": school,
        "action_url": action_url,
    }
    text_body = render_to_string("emails/notification.txt", context)
    html_body = render_to_string("emails/notification.html", context)
    return send_mail(
        subject,
        text_body,
        settings.DEFAULT_FROM_EMAIL,
        addresses,
        html_message=html_body,
        fail_silently=True,
    )
