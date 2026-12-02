#!/usr/bin/env bash
# Déploiement / mise à jour sur cPanel (Passenger), à lancer depuis le
# terminal cPanel ou en SSH, après « git pull » :
#
#     bash scripts/deploy.sh
#
# Étapes : environnement virtuel, contrôle de .env, sauvegarde SQLite,
# dépendances, migrations, rôles système, fichiers statiques, contrôles de
# sécurité, redémarrage de l'application.
#
# Variables facultatives :
#   VENV_ACTIVATE=/home/<compte>/virtualenv/<app>/3.12/bin/activate
#   SKIP_PIP=1       ne réinstalle pas les dépendances
#   SKIP_BACKUP=1    pas de sauvegarde avant migration
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$APP_DIR"

step() { printf '\n==> %s\n' "$*"; }
fail() { printf '\nERREUR : %s\n' "$*" >&2; exit 1; }

# --- 1. Environnement virtuel ---------------------------------------------
step "Environnement virtuel"
if [[ -z "${VIRTUAL_ENV:-}" ]]; then
  if [[ -n "${VENV_ACTIVATE:-}" ]]; then
    # shellcheck disable=SC1090
    source "$VENV_ACTIVATE"
  else
    # cPanel crée l'environnement dans ~/virtualenv/<racine de l'app>/<version>/
    candidate="$(find "$HOME/virtualenv" -path "*/bin/activate" 2>/dev/null \
      | grep -F "/$(basename "$APP_DIR")/" | sort | tail -n 1 || true)"
    [[ -n "$candidate" ]] || fail "environnement virtuel introuvable. Lancez la commande « source …/bin/activate » affichée par « Setup Python App », ou définissez VENV_ACTIVATE."
    # shellcheck disable=SC1090
    source "$candidate"
  fi
fi
echo "Python : $(python --version 2>&1) ($(command -v python))"
python - <<'PY' || fail "Python 3.10 ou plus récent est requis."
import sys
sys.exit(0 if sys.version_info >= (3, 10) else 1)
PY

# --- 2. Configuration -----------------------------------------------------
step "Configuration (.env)"
[[ -f .env ]] || fail ".env absent. Copiez .env.example vers .env et complétez-le (voir docs/DEPLOIEMENT_CPANEL.md)."
CONFIG="$(python manage.py shell -c "
from django.conf import settings
d = settings.DATABASES['default']
key = settings.SECRET_KEY or ''
weak = len(key) < 40 or key.startswith(('replace-with', 'django-insecure'))
print('KEY_WEAK=' + ('1' if weak else '0'))
print('DEBUG=' + ('1' if settings.DEBUG else '0'))
print('DB_PATH=' + (d['NAME'] if d['ENGINE'].endswith('sqlite3') else ''))
" 2>&1 | grep -E '^(KEY_WEAK|DEBUG|DB_PATH)=')" || fail "configuration Django illisible : lancez « python manage.py check » pour voir l'erreur."
KEY_WEAK="$(sed -n 's/^KEY_WEAK=//p' <<<"$CONFIG")"
DEBUG_ON="$(sed -n 's/^DEBUG=//p' <<<"$CONFIG")"
DB_PATH="$(sed -n 's/^DB_PATH=//p' <<<"$CONFIG")"
[[ "$KEY_WEAK" == "0" ]] || fail "DJANGO_SECRET_KEY absente, trop courte (< 40 caractères) ou encore à la valeur d'exemple."
if [[ "$DEBUG_ON" == "1" ]]; then
  echo "ATTENTION : DJANGO_DEBUG est activé. À désactiver sur un serveur accessible en ligne."
fi
if [[ -n "$DB_PATH" ]]; then
  echo "Base SQLite : $DB_PATH"
  case "$DB_PATH" in
    "$APP_DIR"/*) echo "ATTENTION : la base est dans le dossier de l'application. Placez-la hors du dépôt (DB_NAME dans .env) pour qu'un « git pull » ne la touche jamais." ;;
  esac
  mkdir -p "$(dirname "$DB_PATH")"
fi

# --- 3. Sauvegarde ----------------------------------------------------------
if [[ -n "$DB_PATH" && -f "$DB_PATH" && -z "${SKIP_BACKUP:-}" ]]; then
  step "Sauvegarde de la base avant migration"
  python manage.py backup_db --label avant-deploiement
fi

# --- 4. Dépendances --------------------------------------------------------
if [[ -z "${SKIP_PIP:-}" ]]; then
  step "Dépendances"
  python -m pip install --upgrade pip --quiet
  python -m pip install -r requirements.txt --quiet
fi

# --- 5. Base de données ----------------------------------------------------
step "Migrations"
python manage.py migrate --noinput
step "Rôles système"
python manage.py sync_roles

# --- 6. Fichiers statiques -------------------------------------------------
step "Fichiers statiques"
python manage.py collectstatic --noinput

# --- 7. Contrôles ------------------------------------------------------------
step "Contrôles de déploiement"
python manage.py check --deploy || echo "(avertissements ci-dessus à examiner)"

# --- 8. Redémarrage --------------------------------------------------------
step "Redémarrage de l'application (Passenger)"
mkdir -p tmp
touch tmp/restart.txt
echo "Terminé. Vérifiez : https://<votre-domaine>/api/public/app-info/"
