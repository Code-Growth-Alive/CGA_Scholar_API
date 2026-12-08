import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_env_file(path):
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        # Retire seulement des guillemets qui encadrent toute la valeur : une
        # valeur comme « ... frame-src 'self' » garde son dernier guillemet.
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if key:
            os.environ.setdefault(key, value)


_load_env_file(BASE_DIR / ".env")


def _project_path(value):
    """Chemin issu de .env : un chemin relatif est rapporté au dossier du projet
    (Passenger, cron et le terminal n'ont pas le même répertoire courant)."""
    return (BASE_DIR / Path(value).expanduser()).resolve()

# Désactivé par défaut : seul DJANGO_DEBUG=True dans .env l'active (développement).
DEBUG = os.environ.get("DJANGO_DEBUG", "False").lower() in ("true", "1", "yes")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = "django-insecure-development-only"
    else:
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY must be set when DJANGO_DEBUG is false."
        )

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        "DJANGO_ALLOWED_HOSTS",
        "localhost,127.0.0.1,[::1],testserver,api.b-shule.com",
    ).split(",")
    if host.strip()
]

# ---------------------------------------------------------------------------
# Applications
# ---------------------------------------------------------------------------

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Paquets tiers
    "rest_framework",
    "corsheaders",
    "django_filters",
    "drf_spectacular",
    "rest_framework_simplejwt.token_blacklist",
    # Locales
    "core",
    "academic.apps.AcademicConfig",
    "saas.apps.SaasConfig",
    "attendance.apps.AttendanceConfig",
    "fees.apps.FeesConfig",
    "payroll.apps.PayrollConfig",
    "treasury.apps.TreasuryConfig",
    "sync.apps.SyncConfig",
    "bulk.apps.BulkConfig",
]

# ---------------------------------------------------------------------------
# Couches intermédiaires (middleware)
# ---------------------------------------------------------------------------

MIDDLEWARE = [
    "core.security.LocalhostAwareSecurityMiddleware",
    "core.logging.RequestIDMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "core.security.SecurityHeadersMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# LocalhostAwareSecurityMiddleware hérite de SecurityMiddleware : l'alerte
# « SecurityMiddleware absent » de « check --deploy » ne s'applique pas.
SILENCED_SYSTEM_CHECKS = ["security.W001"]

ROOT_URLCONF = "main.urls"

X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_HSTS_SECONDS = 0 if DEBUG else 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = not DEBUG
SECURE_HSTS_PRELOAD = not DEBUG
SECURE_SSL_REDIRECT = os.environ.get(
    "SECURE_SSL_REDIRECT", "False" if DEBUG else "True"
).lower() in ("true", "1", "yes")
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = os.environ.get(
    "SESSION_COOKIE_SECURE", "False" if DEBUG else "True"
).lower() in ("true", "1", "yes")
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 60 * 60 * 8
CSRF_COOKIE_SECURE = SESSION_COOKIE_SECURE
CSRF_COOKIE_SAMESITE = "Lax"
FRONTEND_URL = os.environ.get("FRONTEND_URL", "https://scholar-cga.netlify.app/")
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "CSRF_TRUSTED_ORIGINS", FRONTEND_URL
    ).split(",")
    if origin.strip()
]
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "CORS_ALLOWED_ORIGINS", os.environ.get("FRONTEND_URL", "")
    ).split(",")
    if origin.strip()
]
CORS_ALLOW_CREDENTIALS = True

SECURITY_CSP_REPORT_ONLY = os.environ.get(
    "SECURITY_CSP_REPORT_ONLY", "True" if DEBUG else "False"
).lower() in ("true", "1", "yes")
SECURITY_CSP = os.environ.get(
    "SECURITY_CSP",
    "default-src 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'none'; "
    "form-action 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self'; "
    "frame-src 'self'",
)
SECURITY_PERMISSIONS_POLICY = os.environ.get(
    "SECURITY_PERMISSIONS_POLICY",
    "camera=(), microphone=(), geolocation=(), payment=(), usb=(), "
    "accelerometer=(), gyroscope=(), magnetometer=()",
)

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "main.wsgi.application"

# ---------------------------------------------------------------------------
# Base de données
# ---------------------------------------------------------------------------

DB_ENGINE = os.environ.get("DB_ENGINE", "django.db.backends.sqlite3")
DB_IS_SQLITE = DB_ENGINE.endswith("sqlite3")
if not DB_IS_SQLITE:
    import pymysql

    pymysql.install_as_MySQLdb()

DB_NAME = os.environ.get("DB_NAME", "db.sqlite3" if DB_IS_SQLITE else "cgascholar")
if DB_IS_SQLITE:
    DB_NAME = str(_project_path(DB_NAME))

DATABASES = {
    "default": {
        "ENGINE": DB_ENGINE,
        "NAME": DB_NAME,
        "USER": os.environ.get("DB_USER", ""),
        "PASSWORD": os.environ.get("DB_PASSWORD", ""),
        "HOST": os.environ.get("DB_HOST", ""),
        "PORT": os.environ.get("DB_PORT", "" if DB_IS_SQLITE else "3306"),
        "CONN_MAX_AGE": int(
            os.environ.get("DB_CONN_MAX_AGE", "0" if DB_IS_SQLITE else "60")
        ),
        "CONN_HEALTH_CHECKS": True,
        "OPTIONS": (
            {
                # Passenger lance plusieurs processus : WAL et transactions
                # IMMEDIATE évitent les erreurs « database is locked ».
                "timeout": int(os.environ.get("SQLITE_TIMEOUT", "20")),
                "transaction_mode": "IMMEDIATE",
                "init_command": (
                    "PRAGMA journal_mode=WAL;"
                    "PRAGMA synchronous=NORMAL;"
                    "PRAGMA foreign_keys=ON;"
                ),
            }
            if DB_IS_SQLITE
            else {"charset": "utf8mb4"}
        ),
    }
}

# Sauvegardes de la base SQLite (commande « backup_db »).
BACKUP_DIR = _project_path(
    os.environ.get(
        "BACKUP_DIR",
        Path(DATABASES["default"]["NAME"]).parent / "backups"
        if DB_IS_SQLITE
        else BASE_DIR / "backups",
    )
)
BACKUP_KEEP = int(os.environ.get("BACKUP_KEEP", "14"))

# ---------------------------------------------------------------------------
# Authentification
# ---------------------------------------------------------------------------

AUTH_USER_MODEL = "saas.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ---------------------------------------------------------------------------
# i18n (internationalisation)
# ---------------------------------------------------------------------------

LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "Africa/Kigali"
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------------------
# Fichiers statiques et médias
# ---------------------------------------------------------------------------

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}

MEDIA_URL = "media/"
MEDIA_ROOT = _project_path(os.environ.get("MEDIA_ROOT", BASE_DIR / "media"))
# Sans serveur dédié aux fichiers (cPanel/Passenger), Django sert lui-même
# les fichiers téléversés (logos, pièces justificatives).
SERVE_MEDIA = os.environ.get("SERVE_MEDIA", "True").lower() in ("true", "1", "yes")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------------------
# Django REST Framework
# ---------------------------------------------------------------------------

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_PAGINATION_CLASS": "core.pagination.StandardPagination",
    "PAGE_SIZE": 20,
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_THROTTLE_RATES": {
        "login": "10/min",
        "register": "5/hour",
        "password_reset": "5/hour",
        "sync": "120/min",
        "bulk": "30/min",
        "public": "60/min",
    },
}

# ---------------------------------------------------------------------------
# Authentification applicative
# ---------------------------------------------------------------------------

AUTH_MAX_FAILED_ATTEMPTS = int(os.environ.get("AUTH_MAX_FAILED_ATTEMPTS", "5"))
AUTH_LOCKOUT_MINUTES = int(os.environ.get("AUTH_LOCKOUT_MINUTES", "15"))
PASSWORD_RESET_TIMEOUT = int(os.environ.get("PASSWORD_RESET_TIMEOUT", "3600"))
REGISTRATION_AUTO_ACTIVATE = os.environ.get(
    "REGISTRATION_AUTO_ACTIVATE", "False"
).lower() in ("true", "1", "yes")
# Mot de passe initial des comptes créés ou réinitialisés par l'administrateur.
# Vide = mot de passe aléatoire de 12 caractères. Dans tous les cas, l'utilisateur
# doit le changer à la première connexion (must_change_password).
DEFAULT_USER_PASSWORD = os.environ.get("DEFAULT_USER_PASSWORD", "")

# ---------------------------------------------------------------------------
# Identité de l'application (page d'accueil et /api/public/app-info/)
# ---------------------------------------------------------------------------

APP_NAME = os.environ.get("APP_NAME", "B-Shule")
APP_TAGLINE = os.environ.get(
    "APP_TAGLINE", "Gestion scolaire : élèves, présences, frais et trésorerie"
)
APP_ORGANIZATION = os.environ.get("APP_ORGANIZATION", "Code Growth Alive")
APP_VERSION = os.environ.get("APP_VERSION", "1.1.0")
APP_ENVIRONMENT = os.environ.get(
    "APP_ENVIRONMENT", "développement" if DEBUG else "production"
)
# Vide = logos B-Shule fournis dans core/static/branding/.
APP_LOGO_URL = os.environ.get("APP_LOGO_URL", "")
APP_SYMBOL_URL = os.environ.get("APP_SYMBOL_URL", "")
APP_FAVICON_URL = os.environ.get("APP_FAVICON_URL", "")
APP_PARTNER_LOGO_URL = os.environ.get("APP_PARTNER_LOGO_URL", "")
APP_SUPPORT_EMAIL = os.environ.get("APP_SUPPORT_EMAIL", "")
# ---------------------------------------------------------------------------
# E-mail (authentification et notifications)
# ---------------------------------------------------------------------------

EMAIL_BACKEND = os.environ.get(
    "EMAIL_BACKEND",
    "django.core.mail.backends.console.EmailBackend"
    if DEBUG
    else "django.core.mail.backends.smtp.EmailBackend",
)
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "no-reply@bshule.local")
EMAIL_HOST = os.environ.get("EMAIL_HOST", "localhost")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = os.environ.get("EMAIL_USE_TLS", "true").lower() in ("true", "1", "yes")
EMAIL_USE_SSL = os.environ.get("EMAIL_USE_SSL", "false").lower() in ("true", "1", "yes")
# Délai maximal (secondes) d'une connexion SMTP : sans lui, un serveur muet
# bloque l'envoi indéfiniment.
EMAIL_TIMEOUT = int(os.environ.get("EMAIL_TIMEOUT", "10"))
# Envoi des e-mails en arrière-plan, après la réponse (False : envoi immédiat).
EMAIL_ASYNC = os.environ.get("EMAIL_ASYNC", "true").lower() in ("true", "1", "yes")

# ---------------------------------------------------------------------------
# Simple JWT
# ---------------------------------------------------------------------------

from datetime import timedelta

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=2),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
}

# ---------------------------------------------------------------------------
# Journalisation
# ---------------------------------------------------------------------------

LOG_LEVEL = os.environ.get("LOG_LEVEL", "DEBUG" if DEBUG else "INFO").upper()
LOG_FORMAT = os.environ.get("LOG_FORMAT", "console" if DEBUG else "json").lower()
LOG_FORMATTER = "json" if LOG_FORMAT == "json" else "verbose"
LOG_DIR = _project_path(os.environ.get("LOG_DIR", BASE_DIR / "logs"))
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_MAX_BYTES = int(os.environ.get("LOG_MAX_BYTES", str(10 * 1024 * 1024)))
LOG_BACKUP_COUNT = int(os.environ.get("LOG_BACKUP_COUNT", "5"))

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "[{asctime}] {levelname} {name} {request_id} {message}",
            "style": "{",
            "defaults": {"request_id": "-"},
        },
        "json": {
            "()": "core.logging.JsonFormatter",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": LOG_FORMATTER,
            "level": LOG_LEVEL,
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": str(LOG_DIR / "django.log"),
            "maxBytes": LOG_MAX_BYTES,
            "backupCount": LOG_BACKUP_COUNT,
            "encoding": "utf-8",
            "formatter": LOG_FORMATTER,
            "level": LOG_LEVEL,
        },
        "errors": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": str(LOG_DIR / "errors.log"),
            "maxBytes": LOG_MAX_BYTES,
            "backupCount": LOG_BACKUP_COUNT,
            "encoding": "utf-8",
            "formatter": LOG_FORMATTER,
            "level": "ERROR",
        },
    },
    "root": {
        "handlers": ["console", "file", "errors"],
        "level": LOG_LEVEL,
    },
    "loggers": {
        "django": {
            "handlers": ["console", "file", "errors"],
            "level": "WARNING",
            "propagate": False,
        },
        "django.request": {
            "handlers": ["console", "file", "errors"],
            "level": "ERROR",
            "propagate": False,
        },
        "django.server": {
            "handlers": ["console"],
            "level": "WARNING",
            "propagate": False,
        },
        "core.request": {
            "handlers": ["console", "file"],
            "level": "INFO",
            "propagate": False,
        },
        "core.notifications": {
            "handlers": ["console", "file", "errors"],
            "level": LOG_LEVEL,
            "propagate": False,
        },
    },
}

# ---------------------------------------------------------------------------
# DRF Spectacular (OpenAPI / Swagger)
# ---------------------------------------------------------------------------

SPECTACULAR_SETTINGS = {
    "DISABLE_ERRORS_AND_WARNINGS": not DEBUG,
    "TITLE": "API B-Shule",
    "DESCRIPTION": (
        "API REST de B-Shule pour la gestion multi-établissements : "
        "comptes, vie scolaire, frais, trésorerie, paie, synchronisation et imports. "
        "Les descriptions et résumés des opérations sont en français. "
        "Les noms de routes, paramètres et champs JSON restent inchangés pour "
        "préserver le contrat d'intégration."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "POSTPROCESSING_HOOKS": [
        "drf_spectacular.hooks.postprocess_schema_enums",
        "main.openapi.postprocess_french_schema",
    ],
    "ENUM_NAME_OVERRIDES": {
        "CurrencyEnum": "saas.models.CURRENCY_CHOICES",
        "AttendanceSessionStatusEnum": "attendance.models.ATTENDANCE_SESSION_STATUS_CHOICES",
        "AttendanceLineStatusEnum": "attendance.models.ATTENDANCE_LINE_STATUS_CHOICES",
        "PayslipStatusEnum": "payroll.models.PAYSLIP_STATUS_CHOICES",
        "PayslipLineTypeEnum": "payroll.models.PayslipLine.LineType",
        "TransactionStatusEnum": "treasury.models.TRANSACTION_STATUS_CHOICES",
        "TransactionTypeEnum": "treasury.models.Transaction.Type",
        "AllocationBucketEnum": "treasury.models.AllocationRuleLine.Bucket",
    },
}
