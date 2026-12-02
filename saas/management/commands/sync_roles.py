"""Crée les rôles système manquants (``--reset`` rétablit leurs permissions par défaut).

Usage :
    python manage.py sync_roles [--reset]
"""

from django.core.management.base import BaseCommand

from core.rbac import sync_system_roles
from saas.models import RoleDefinition


class Command(BaseCommand):
    help = "Crée ou réinitialise les rôles système (types d'utilisateurs) et leurs permissions."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Rétablit les permissions par défaut des rôles système existants.",
        )

    def handle(self, *args, **options):
        created = sync_system_roles(RoleDefinition, reset=options["reset"])
        self.stdout.write(
            self.style.SUCCESS(
                f"Rôles système : {created} créé(s)"
                + (", permissions par défaut rétablies." if options["reset"] else ".")
            )
        )
