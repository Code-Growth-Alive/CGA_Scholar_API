# B-Shule

Backend de gestion scolaire multi-établissements construit avec Django et Django REST Framework. Il fournit une API pour la gestion des établissements, des élèves et du personnel, des présences, des frais, de la trésorerie et de la paie.

Le dépôt contient également des API de synchronisation et d'import. Il ne contient pas d'application frontend.

## API et documentation

| Ressource | URL de production |
|---|---|
| API | <https://api.b-shule.com/api/> |
| Swagger UI | <https://api.b-shule.com/api/docs/> |
| Schéma OpenAPI | <https://api.b-shule.com/api/schema/> |
| ReDoc | <https://api.b-shule.com/api/redoc/> |

`GET /api/public/app-info/` renvoie le nom, la version et les logos de l'application (`logo_url`, `symbol_url`, `favicon_url`). Sans `APP_LOGO_URL` / `APP_SYMBOL_URL` / `APP_FAVICON_URL`, ce sont les logos B-Shule fournis dans `core/static/branding/`.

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

## Dernières corrections (08/12/2026)

Corrections des anomalies backend du test de bout en bout du 07/12/2026 sur
<https://b-shule.netlify.app> (tâches B1 à B9 du rapport de test).

| Tâche | Correction |
|---|---|
| B1, B2 | Les e-mails partent en arrière-plan, après la réponse (`EMAIL_ASYNC`, `EMAIL_TIMEOUT`) : plus d'erreur `504` à la création de compte, à la demande de sortie ou d'annulation. |
| B3 | Un paiement en CDF sur une dette en USD (ou l'inverse) est converti au taux du jour et imputé sur la dette (`applied_amount`, `applied_currency`, `applied_rate`). Sans taux, il est refusé. |
| B4 | Règles de l'école : `paper_width_mm` n'est exigée que pour le format « Personnalisé ». Enregistrement tout ou rien. |
| B5 | `copy-fee-scales` corrigé (erreur `500`), échéances copiées ; `POST /school-years/` accepte `copy_fee_scales_from`. |
| B6 | Abonnement : `end_date` facultative (fin du premier cycle de facturation). |
| B7 | Journal d'audit complet (remise, classe, barème, établissement, règles, rôles, promoteur, responsable) et lisible (`user_name`, `summary`, `changes`…). |
| B8 | Une seule demande d'extourne en attente par pièce (`409` sinon) ; champ `pending_reversal`. |
| B9 | Le Directeur n'a plus aucune permission financière ; les données de référence communes se limitent à l'établissement, aux années, aux sections et aux classes. |

Les tâches frontend (F1 à F15) concernent l'application cliente ; les champs
d'API utiles sont décrits dans [Intégration frontend](docs/FRONTEND_INTEGRATION.md#13-retours-du-test-du-07122026).
Mise en production : `bash scripts/deploy.sh` applique les migrations
`core.0005`, `saas.0016` et `treasury.0009` (voir le [guide de
déploiement](docs/DEPLOIEMENT_CPANEL.md)).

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

# Non-régression des retours du test du 07/12/2026
python manage.py test main.tests_test_feedback

# Suite complète (exécution en série ; désactiver la redirection HTTPS en local)
SECURE_SSL_REDIRECT=False SESSION_COOKIE_SECURE=False python manage.py test
```

La suite complète compte 179 tests. Vérifiez la configuration de la base de test avant d'exécuter les tests, notamment si vous utilisez MySQL.

Le plan de test de bout en bout peut être rejoué côté API avec un fichier
`test.http` local (extension VS Code « REST Client »). Ce fichier n'est pas
versionné car il contient des identifiants : ne l'exécutez qu'avec des
comptes et une école de test.

## Structure

- `main/` : configuration Django (`settings.py`, URLs) et tests transverses.
- `core/` : permissions et rôles (`rbac.py`), approbations, journal d'audit, notifications par e-mail, tableaux de bord ; `core/static/branding/` contient les logos B-Shule.
- `saas/` : utilisateurs, établissements, abonnements, paramètres et authentification.
- `academic/`, `attendance/` : données scolaires et présences.
- `fees/`, `treasury/`, `payroll/` : frais, trésorerie et paie.
- `sync/`, `bulk/` : synchronisation et imports.
- `templates/` : page d'accueil et modèles des e-mails.
- `diagrams/` : diagrammes PlantUML des modèles (sources `.puml` et images).
- `scripts/deploy.sh` : déploiement sur le serveur cPanel.
- `docs/prochaine_version/` : travaux préparés pour la version suivante (cours, notes, horaires).

## Documentation

### API et exploitation

- [Guide API](docs/API_DOCUMENTATION.md) : authentification, établissement actif, conventions et parcours principaux
- [Catalogue des opérations OpenAPI](docs/API_ENDPOINTS.md) : chaque route, ses paramètres et ses réponses
- [Rôles, permissions et approbations](docs/ROLES_AND_PERMISSIONS.md)
- [Déploiement sur cPanel](docs/DEPLOIEMENT_CPANEL.md)
- [Données de démonstration](docs/DEMO_DATA.md) : comptes et exemples de requêtes

### Architecture et projet

- [Architecture système](docs/SYSTEM_ARCHITECTURE.md)
- [Architecture de la base de données](docs/DATABASE_ARCHITECTURE.md)
- [Architecture offline-first](docs/OFFLINE_FIRST_ARCHITECTURE.md)
- [Intégration frontend](docs/FRONTEND_INTEGRATION.md) (aussi en [PDF](docs/FRONTEND_INTEGRATION.pdf))
- [Feuille de route](docs/IMPLEMENTATION_ROADMAP.md)
- [Traçabilité des exigences](docs/REQUIREMENTS_TRACEABILITY.md)
- [Audit technique](docs/TECHNICAL_AUDIT.md) et [audit de sécurité](docs/SECURITY_AUDIT.md)
- [Exemples CSV](docs/examples/csv/)
