"""Éléments de déploiement : sauvegarde SQLite, service des médias."""

import io
import sqlite3
import tempfile
from pathlib import Path

from django.conf import settings
from django.core.management import CommandError, call_command
from django.test import SimpleTestCase, override_settings


class BackupCommandTests(SimpleTestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root / "base.sqlite3"
        with sqlite3.connect(self.source) as conn:
            conn.execute("CREATE TABLE t (x INTEGER)")
            conn.execute("INSERT INTO t VALUES (42)")
        conn.close()
        self.databases_setting = {
            "default": {**settings.DATABASES["default"], "NAME": str(self.source)}
        }

    def run_backup(self, **options):
        out = io.StringIO()
        with override_settings(DATABASES=self.databases_setting, BACKUP_DIR=self.root / "bk"):
            call_command("backup_db", stdout=out, **options)
        return out.getvalue()

    def test_backup_copies_data_and_rotates(self):
        for label in ("a", "b", "c"):
            self.run_backup(label=label, keep=2)
        backups = sorted((self.root / "bk").glob("base-*.sqlite3"))
        self.assertEqual(len(backups), 2)
        with sqlite3.connect(backups[-1]) as conn:
            self.assertEqual(conn.execute("SELECT x FROM t").fetchone()[0], 42)
        conn.close()

    def test_backup_refuses_non_sqlite(self):
        mysql = {"default": {**settings.DATABASES["default"], "ENGINE": "django.db.backends.mysql"}}
        with override_settings(DATABASES=mysql):
            with self.assertRaises(CommandError):
                call_command("backup_db", stdout=io.StringIO())


class MediaServingTests(SimpleTestCase):
    def test_uploaded_files_are_served_without_debug(self):
        with tempfile.TemporaryDirectory() as media:
            (Path(media) / "logos").mkdir()
            (Path(media) / "logos" / "ecole.txt").write_text("logo")
            with override_settings(MEDIA_ROOT=media):
                resp = self.client.get(
                    "/media/logos/ecole.txt", HTTP_HOST="localhost", secure=True
                )
                self.assertEqual(resp.status_code, 200)
                self.assertEqual(b"".join(resp.streaming_content), b"logo")
                missing = self.client.get(
                    "/media/../settings.py", HTTP_HOST="localhost", secure=True
                )
                self.assertIn(missing.status_code, (400, 404))


class EnvFileTests(SimpleTestCase):
    def test_quotes_inside_values_are_kept(self):
        import os

        from main.settings import _load_env_file

        keys = ("CGA_T_CSP", "CGA_T_PWD", "CGA_T_QUOTED")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / ".env"
            path.write_text(
                "CGA_T_CSP=default-src 'self'; frame-src 'self'\n"
                "CGA_T_PWD=#secret@2026\n"
                'CGA_T_QUOTED="B-Shule"\n',
                encoding="utf-8",
            )
            try:
                _load_env_file(path)
                self.assertEqual(os.environ["CGA_T_CSP"], "default-src 'self'; frame-src 'self'")
                self.assertEqual(os.environ["CGA_T_PWD"], "#secret@2026")
                self.assertEqual(os.environ["CGA_T_QUOTED"], "B-Shule")
            finally:
                for key in keys:
                    os.environ.pop(key, None)


class NotificationDeliveryTests(SimpleTestCase):
    """Un serveur SMTP défaillant ne doit ni bloquer ni faire échouer la requête."""

    databases = {"default"}

    def test_mail_is_sent_after_commit_and_errors_are_swallowed(self):
        from unittest import mock

        from django.core import mail
        from django.db import transaction

        from core.notifications import send_notification

        mail.outbox.clear()
        with transaction.atomic():
            sent = send_notification("password_changed", message="m", recipients=["a@x.test"])
            self.assertEqual(sent, 1)
            self.assertEqual(len(mail.outbox), 0)  # rien tant que la transaction est ouverte
        self.assertEqual(len(mail.outbox), 1)

        with mock.patch("core.notifications.send_mail", side_effect=TimeoutError("smtp muet")):
            with self.assertLogs("core.notifications", level="WARNING"):
                send_notification("password_changed", message="m", recipients=["a@x.test"])

    def test_smtp_backend_sends_in_background(self):
        from unittest import mock

        from core.notifications import send_notification

        with override_settings(
            EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend", EMAIL_ASYNC=True
        ), mock.patch("core.notifications.threading.Thread") as thread:
            send_notification("password_changed", message="m", recipients=["a@x.test"])
        thread.assert_called_once()
        thread.return_value.start.assert_called_once()

    def test_email_timeout_is_configured(self):
        self.assertGreater(settings.EMAIL_TIMEOUT, 0)
