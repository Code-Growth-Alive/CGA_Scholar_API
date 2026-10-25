"""Chiffrement au repos des gabarits biométriques.

Activez `BIOMETRIC_ENCRYPTION_KEY` en production. La valeur peut être une clé
Fernet (44 caractères base64) ou une phrase secrète quelconque : dans ce cas une
clé Fernet est dérivée par SHA-256.
"""
import base64
import hashlib
import logging

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

logger = logging.getLogger(__name__)

PREFIX = "enc:v1:"


def _fernet():
    raw = getattr(settings, "BIOMETRIC_ENCRYPTION_KEY", "") or ""
    if not raw:
        return None
    try:
        from cryptography.fernet import Fernet
    except ImportError as exc:  # pragma: no cover - dépend de l'environnement
        raise ImproperlyConfigured(
            "cryptography est requis pour chiffrer les gabarits biométriques."
        ) from exc
    try:
        key = raw.encode()
        base64.urlsafe_b64decode(key)
        if len(base64.urlsafe_b64decode(key)) != 32:
            raise ValueError
    except Exception:
        key = base64.urlsafe_b64encode(hashlib.sha256(raw.encode()).digest())
    return Fernet(key)


def encryption_enabled():
    return bool(getattr(settings, "BIOMETRIC_ENCRYPTION_KEY", ""))


def encrypt_template(value):
    """Chiffre un gabarit texte. Idempotent sur une valeur déjà chiffrée."""
    if not value or value.startswith(PREFIX):
        return value
    fernet = _fernet()
    if fernet is None:
        return value
    token = fernet.encrypt(value.encode("utf-8")).decode("ascii")
    return f"{PREFIX}{token}"


def decrypt_template(value):
    """Déchiffre un gabarit. Les anciennes valeurs en clair restent lisibles."""
    if not value or not value.startswith(PREFIX):
        return value
    fernet = _fernet()
    if fernet is None:
        raise ImproperlyConfigured(
            "BIOMETRIC_ENCRYPTION_KEY est requis pour déchiffrer ce gabarit."
        )
    from cryptography.fernet import InvalidToken

    try:
        return fernet.decrypt(value[len(PREFIX):].encode("ascii")).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("Gabarit biométrique illisible (clé incorrecte).") from exc
