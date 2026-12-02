# CGA Scholar

Backend de gestion scolaire multi-établissements construit avec Django et Django REST Framework. Il fournit une API pour la gestion des établissements, des élèves et du personnel, des présences, des frais, de la trésorerie et de la paie.

Le dépôt contient également des API de synchronisation et d'import. Il ne contient pas d'application frontend.

## API et documentation

| Ressource | URL de production |
|---|---|
| API | <https://api.codegrowthalive.com/api/> |
| Swagger UI | <https://api.codegrowthalive.com/api/docs/> |
| Schéma OpenAPI | <https://api.codegrowthalive.com/api/schema/> |
| ReDoc | <https://api.codegrowthalive.com/api/redoc/> |

La plupart des routes nécessitent une authentification JWT. Consultez le [guide API](docs/API_DOCUMENTATION.md) pour les permissions et la sélection de l'établissement, et le [catalogue des opérations](docs/API_ENDPOINTS.md) pour les méthodes, paramètres et réponses. Le schéma OpenAPI de l'environnement utilisé fait foi en cas de divergence.

## Installation locale

Prérequis : Python 3.10 ou plus récent, `pip` et un environnement virtuel. SQLite est utilisé par défaut (version de test) ; une configuration MySQL est également disponible.

```bash
git clone https://github.com/DestinBir/CGA_Scholar.git
cd CGA_Scholar
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

Modifiez `.env` pour le développement local :

- définissez `DJANGO_DEBUG=True` et `DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1`;
- définissez `SECURE_SSL_REDIRECT=False` et `SESSION_COOKIE_SECURE=False` pour utiliser HTTP en local ;
- remplacez `DJANGO_SECRET_KEY` par une clé secrète propre à votre environnement ;
- laissez les variables `DB_*` commentées pour utiliser SQLite.

Si `.env` existe déjà, la commande `cp -n` le conserve : vérifiez sa configuration avant de continuer. Ne partagez pas ce fichier et n'utilisez pas ces réglages de développement en production.

```bash
python manage.py migrate
python manage.py runserver
```

L'API locale est accessible sur <http://localhost:8000/api/> et Swagger sur <http://localhost:8000/api/docs/>.

## Déploiement (cPanel)

Le guide [Déploiement sur cPanel](docs/DEPLOIEMENT_CPANEL.md) couvre
l'application Python (Passenger), le fichier `.env`, l'emplacement de la base
SQLite hors du dépôt, les sauvegardes et le dépannage. Sur le serveur, après
chaque `git pull` :

```bash
bash scripts/deploy.sh
```

Le script sauvegarde la base, installe les dépendances, applique les
migrations, synchronise les rôles, collecte les fichiers statiques et
redémarre l'application. Sauvegarde manuelle : `python manage.py backup_db`.

La base SQLite (`*.sqlite3`) n'est plus versionnée : placez-la hors du dépôt
avec `DB_NAME` dans `.env`. Sur un serveur existant, copiez d'abord
`db.sqlite3` hors du dépôt avant tout `git pull` (voir la section 0 du guide).

## Données de démonstration

Sur une **base locale ou de test isolée uniquement** :

```bash
python manage.py seed_demo
```

La commande crée une école de démonstration, des comptes et des données couvrant les principaux modules. Elle est idempotente. Les comptes ont un mot de passe public : ne les créez jamais dans une base de production ou accessible publiquement.

Le détail des comptes, des données et des exemples de requêtes se trouve dans [Données de démonstration](docs/DEMO_DATA.md). L'option `--reset` supprime les données de l'école de démonstration avant de les recréer : vérifiez la base ciblée avant de l'utiliser.

Pour essayer la connexion **sur le serveur local**, après avoir lancé le seed :

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"directeur","password":"123456789"}'
```

La réponse contient notamment `access` et `refresh`. Envoyez le jeton d'accès dans l'en-tête `Authorization: Bearer <access>` pour les routes protégées. En production, utilisez uniquement des comptes réels autorisés.

## Rôles et permissions

L'accès repose sur des types d'utilisateurs (Promoteur, Proviseur, Directeur,
Préfet, Caissier / Percepteur, Comptable, Administrateur et rôles
personnalisés) porteurs de permissions. Ces permissions peuvent être
adaptées pour un seul établissement (`/api/schools/{id}/roles/`). Après une
mise à jour :

```bash
python manage.py migrate
python manage.py sync_roles          # crée les rôles système manquants
# python manage.py sync_roles --reset  # rétablit leurs permissions par défaut
```

Voir [Rôles et permissions](docs/ROLES_AND_PERMISSIONS.md) pour la matrice des
droits, le circuit d'approbation du promoteur et les points à clarifier avec le
client.

## Tests

```bash
# Tests des données de démonstration
python manage.py test saas.tests_seed

# Suite complète (exécution en série ; désactiver la redirection HTTPS en local)
SECURE_SSL_REDIRECT=False SESSION_COOKIE_SECURE=False python manage.py test
```

Vérifiez la configuration de la base de test avant d'exécuter les tests, notamment si vous utilisez MySQL.

## Structure

- `saas/` : utilisateurs, établissements, abonnements et authentification.
- `academic/`, `attendance/` : données scolaires et présences.
- `fees/`, `treasury/`, `payroll/` : frais, trésorerie et paie.
- `sync/`, `bulk/` : synchronisation et imports.

## Documentation

### API et données de test

- [Index de la documentation API](docs/API_DOCUMENTATION_INDEX.md)
- [Démarrage rapide](docs/API_QUICK_START.md)
- [Déploiement sur cPanel](docs/DEPLOIEMENT_CPANEL.md)
- [Guide API](docs/API_DOCUMENTATION.md)
- [Rôles, permissions et approbations](docs/ROLES_AND_PERMISSIONS.md)
- [Catalogue des opérations OpenAPI](docs/API_ENDPOINTS.md)
- [URLs par module](docs/API_URLS_BY_MODULE.md) et [catalogue des URLs](docs/API_URLS_COMPLETE.md)
- [Détails et exemples de réponses](docs/API_ENDPOINTS_DETAILS.md)
- [Données de démonstration](docs/DEMO_DATA.md), [exemples](docs/SEEDDATA_EXAMPLES.md) et [guide de test](docs/SEEDDATA_TESTS.md)
- [Résumé de la documentation](docs/DOCUMENTATION_SUMMARY.md)

### Architecture et projet

- [Architecture système](docs/SYSTEM_ARCHITECTURE.md)
- [Architecture de la base de données](docs/DATABASE_ARCHITECTURE.md)
- [Architecture offline-first](docs/OFFLINE_FIRST_ARCHITECTURE.md)
- [Intégration frontend](docs/FRONTEND_INTEGRATION.md)
- [Feuille de route](docs/IMPLEMENTATION_ROADMAP.md)
- [Traçabilité des exigences](docs/REQUIREMENTS_TRACEABILITY.md)
- [Audit technique](docs/TECHNICAL_AUDIT.md) et [audit de sécurité](docs/SECURITY_AUDIT.md)
- [Exemples CSV](docs/examples/csv/)
