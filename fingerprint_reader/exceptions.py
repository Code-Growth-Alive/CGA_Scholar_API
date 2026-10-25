class BiometricError(Exception):
    """Erreur générique du module biométrique."""


class BackendUnavailable(BiometricError):
    """Aucun moteur biométrique utilisable n'est installé/configuré."""


class InvalidImage(BiometricError):
    """Image absente, illisible, trop petite ou de qualité insuffisante."""


class TemplateError(BiometricError):
    """Gabarit absent, corrompu ou incompatible."""
