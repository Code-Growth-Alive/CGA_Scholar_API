"""Chiffrement autonome des gabarits biométriques.

La clé est fournie par l'appelant. Une clé Fernet valide (32 octets encodés en
base64 urlsafe) est utilisée telle quelle ; toute autre phrase secrète est
transformée en clé Fernet par SHA-256.
"""
import base64
import hashlib

PREFIX = "enc:v1:"


def _fernet(key):
    if not key:
        return None
    try:
        from cryptography.fernet import Fernet
    except ImportError as exc:  # pragma: no cover - dépend de l'environnement
        raise RuntimeError(
            "cryptography est requis pour chiffrer les gabarits biométriques."
        ) from exc

    raw = key.encode() if isinstance(key, str) else key
    try:
        base64.urlsafe_b64decode(raw)
        decoded = base64.urlsafe_b64decode(raw)
        if len(decoded) != 32:
            raise ValueError
        fernet_key = raw
    except Exception:
        fernet_key = base64.urlsafe_b64encode(hashlib.sha256(raw).digest())
    return Fernet(fernet_key)


def encryption_enabled(key=None):
    return bool(key)


def encrypt_template(value, key=None):
    """Chiffre un gabarit texte. Idempotent sur une valeur déjà chiffrée."""
    if not value or value.startswith(PREFIX):
        return value
    fernet = _fernet(key)
    if fernet is None:
        return value
    token = fernet.encrypt(value.encode("utf-8")).decode("ascii")
    return f"{PREFIX}{token}"


def decrypt_template(value, key=None):
    """Déchiffre un gabarit. Les anciennes valeurs en clair restent lisibles."""
    if not value or not value.startswith(PREFIX):
        return value
    fernet = _fernet(key)
    if fernet is None:
        raise ValueError("Une clé est requise pour déchiffrer ce gabarit.")

    from cryptography.fernet import InvalidToken

    try:
        return fernet.decrypt(value[len(PREFIX):].encode("ascii")).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("Gabarit biométrique illisible (clé incorrecte).") from exc
