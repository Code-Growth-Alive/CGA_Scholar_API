"""Sauvegarde à chaud de la base SQLite.

Utilise l'API de sauvegarde de SQLite : la copie est cohérente même si
l'application écrit pendant l'opération (mode WAL). Les sauvegardes les plus
anciennes au-delà de ``BACKUP_KEEP`` sont supprimées.

    python manage.py backup_db
    python manage.py backup_db --label avant-migration --keep 30
"""

import sqlite3
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone


class Command(BaseCommand):
    help = "Sauvegarde la base SQLite dans BACKUP_DIR (rotation selon BACKUP_KEEP)."

    def add_arguments(self, parser):
        parser.add_argument("--label", default="", help="Suffixe du fichier (ex. avant-migration).")
        parser.add_argument("--keep", type=int, default=None, help="Nombre de sauvegardes conservées.")
        parser.add_argument("--dir", default=None, help="Dossier de destination (défaut : BACKUP_DIR).")

    def handle(self, *args, **options):
        database = settings.DATABASES["default"]
        if not database["ENGINE"].endswith("sqlite3"):
            raise CommandError(
                "Cette commande ne sauvegarde que SQLite. Pour MySQL, utilisez mysqldump "
                "ou les sauvegardes de cPanel."
            )
        source = Path(database["NAME"])
        if not source.exists():
            raise CommandError(f"Base introuvable : {source}")

        target_dir = Path(options["dir"] or settings.BACKUP_DIR)
        target_dir.mkdir(parents=True, exist_ok=True)
        label = "".join(c for c in options["label"] if c.isalnum() or c in "-_")
        stamp = timezone.localtime().strftime("%Y%m%d-%H%M%S")
        target = target_dir / f"{source.stem}-{stamp}{'-' + label if label else ''}.sqlite3"

        with sqlite3.connect(source) as src, sqlite3.connect(target) as dst:
            src.backup(dst)
        dst.close()
        src.close()

        check = sqlite3.connect(target)
        try:
            result = check.execute("PRAGMA integrity_check").fetchone()[0]
        finally:
            check.close()
        if result != "ok":
            raise CommandError(f"Sauvegarde corrompue ({result}) : {target}")

        keep = options["keep"] if options["keep"] is not None else settings.BACKUP_KEEP
        backups = sorted(target_dir.glob(f"{source.stem}-*.sqlite3"))
        removed = 0
        if keep > 0:
            for old in backups[:-keep]:
                old.unlink()
                removed += 1

        size_kb = target.stat().st_size / 1024
        self.stdout.write(self.style.SUCCESS(f"Sauvegarde créée : {target} ({size_kb:.0f} Ko)"))
        if removed:
            self.stdout.write(f"{removed} ancienne(s) sauvegarde(s) supprimée(s).")
