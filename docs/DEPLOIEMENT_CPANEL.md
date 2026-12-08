# Déploiement sur cPanel (Passenger) — version de test avec SQLite

Ce guide décrit l'installation et la mise à jour de l'API B-Shule sur un
hébergement cPanel disposant de **Setup Python App** (Passenger). La base de
données reste **SQLite** tant que l'application est en phase de test ; le
passage à MySQL est prévu pour une version ultérieure (section 10).

Dans les exemples, remplacez `COMPTE` par le nom du compte cPanel et
`api.example.com` par le domaine de l'API.

## 0. À lire avant toute mise à jour d'un serveur existant

Jusqu'à présent, le fichier `db.sqlite3` était versionné dans Git. Il ne l'est
plus. **Si le serveur contient déjà un clone avec `db.sqlite3`, un `git pull`
supprimera ce fichier.** Avant de mettre à jour :

```bash
mkdir -p ~/cgascholar_data
cp ~/CGA_Scholar/db.sqlite3 ~/cgascholar_data/db.sqlite3
# si des fichiers ont déjà été téléversés (logos…)
[ -d ~/CGA_Scholar/media ] && cp -r ~/CGA_Scholar/media ~/cgascholar_data/media
```

Puis indiquez ce nouvel emplacement dans `.env` (`DB_NAME`, `MEDIA_ROOT`,
section 4) **avant** de lancer `git pull`.

## 1. Prérequis

- cPanel avec **Setup Python App** et **Git Version Control** (ou un accès
  Terminal/SSH).
- Python **3.10 ou plus récent** ; 3.12 recommandé. Les dépendances
  s'adaptent : Django 5.2 (LTS) sur Python 3.10/3.11, Django 6 à partir de 3.12.
- Un certificat SSL actif sur le domaine de l'API (AutoSSL).

## 2. Organisation des dossiers

Les données ne doivent jamais se trouver dans le dossier du code (un
`git pull` ne doit pas pouvoir les toucher) ni dans `public_html`.

```text
/home/COMPTE/
├── CGA_Scholar/              # code (clone Git) = racine de l'application Python
│   ├── .env                  # configuration (non versionnée, chmod 600)
│   ├── passenger_wsgi.py
│   └── staticfiles/          # généré par collectstatic
└── cgascholar_data/          # données (hors dépôt)
    ├── db.sqlite3
    ├── media/                # logos, pièces justificatives
    ├── backups/              # sauvegardes de la base
    └── logs/
```

## 3. Installation

### 3.1 Cloner le dépôt

cPanel → **Git Version Control** → **Create** :

- *Clone URL* : l'URL du dépôt (pour un dépôt privé, ajoutez d'abord la clé
  SSH du compte cPanel comme *deploy key* sur GitHub) ;
- *Repository Path* : `/home/COMPTE/CGA_Scholar`.

En SSH : `git clone <url> ~/CGA_Scholar`.

### 3.2 Créer l'application Python

cPanel → **Setup Python App** → **Create Application** :

| Champ | Valeur |
|---|---|
| Python version | 3.12 (ou la plus récente ≥ 3.10) |
| Application root | `CGA_Scholar` |
| Application URL | le domaine de l'API, par exemple `api.example.com` |
| Application startup file | `passenger_wsgi.py` |
| Application Entry point | `application` |
| Passenger log file | `/home/COMPTE/cgascholar_data/logs/passenger.log` |

Après création, vérifiez que `passenger_wsgi.py` est toujours celui du dépôt
(cPanel peut le remplacer par un fichier d'exemple) :

```bash
cd ~/CGA_Scholar && git diff --stat passenger_wsgi.py   # aucune ligne = inchangé
git checkout -- passenger_wsgi.py                       # si cPanel l'a modifié
```

La page de l'application affiche la commande d'activation de
l'environnement virtuel, du type :

```bash
source /home/COMPTE/virtualenv/CGA_Scholar/3.12/bin/activate && cd /home/COMPTE/CGA_Scholar
```

## 4. Configuration (`.env`)

`.env.example` contient la configuration du serveur `api.b-shule.com`,
sauf les deux secrets. Un fichier `.env.production` complet peut être
préparé sur le poste de l'équipe : il est ignoré par Git et se téléverse sur
le serveur sous le nom `.env`.

```bash
cd ~/CGA_Scholar
cp .env.example .env          # ou téléverser .env.production sous le nom .env
chmod 600 .env
mkdir -p ~/cgascholar_data/{media,backups,logs}
python3 -c "import secrets; print(secrets.token_urlsafe(50))"   # clé secrète
```

Les chemins relatifs de `.env` sont rapportés au dossier du projet :
`../cgascholar_data` désigne `/home/COMPTE/cgascholar_data`, hors du dépôt.

### Variables saisies dans « Setup Python App »

L'écran de l'application propose aussi des *Environment variables*. Elles
**l'emportent sur `.env`**, mais seulement pour le site : le terminal (et donc
`deploy.sh`, `migrate`, `backup_db`, les tâches cron) ne les voit pas. Deux
valeurs différentes pour la même variable donnent un site et des commandes qui
ne travaillent pas sur la même base. Recommandation : **tout mettre dans
`.env` et supprimer ces variables de l'interface**, ou les garder strictement
identiques à `.env`.

Valeurs à renseigner au minimum :

| Variable | Valeur |
|---|---|
| `DJANGO_DEBUG` | `False` |
| `DJANGO_SECRET_KEY` | la clé générée ci-dessus (40 caractères minimum) |
| `DJANGO_ALLOWED_HOSTS` | `api.b-shule.com` |
| `CSRF_TRUSTED_ORIGINS` | `https://api.b-shule.com`, le frontend et, pour les tests, les adresses locales |
| `FRONTEND_URL` | l'adresse exacte du frontend, `https://scholar-cga.netlify.app` (sert aux liens des e-mails : pas de `*`) |
| `CORS_ALLOWED_ORIGINS` | les origines autorisées à appeler l'API depuis un navigateur, séparées par des virgules (pas de `*`) |
| `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE` | `True` (SSL actif) |
| `DB_ENGINE` | `django.db.backends.sqlite3` |
| `DB_NAME` | `../cgascholar_data/db.sqlite3` |
| `MEDIA_ROOT` | `../cgascholar_data/media` |
| `SERVE_MEDIA` | `True` (Django sert `/media/`) |
| `LOG_DIR` | `../cgascholar_data/logs` |
| `EMAIL_*`, `DEFAULT_FROM_EMAIL` | le compte e-mail cPanel. Port `465` : `EMAIL_USE_SSL=True` et `EMAIL_USE_TLS=False` ; port `587` : l'inverse |
| `EMAIL_TIMEOUT`, `EMAIL_ASYNC` | `10` et `True` (par défaut) : les e-mails partent en arrière-plan, après la réponse ; un serveur SMTP lent ou injoignable ne bloque plus les requêtes |
| `APP_LOGO_URL`, `APP_SYMBOL_URL`, `APP_FAVICON_URL` | vides : logos B-Shule fournis (`core/static/branding/`) |
| `DEFAULT_USER_PASSWORD` | vide (mot de passe aléatoire) ou valeur commune imposée |
| `APP_ENVIRONMENT` | `test` tant que l'application est en phase de test |

Les autres variables sont décrites dans `.env.example`.

## 5. Premier déploiement

```bash
source /home/COMPTE/virtualenv/CGA_Scholar/3.12/bin/activate
cd ~/CGA_Scholar
bash scripts/deploy.sh
```

Le script :

1. active l'environnement virtuel (s'il ne l'est pas déjà) et vérifie la
   version de Python ;
2. contrôle `.env` (clé secrète, mode debug, emplacement de la base) ;
3. sauvegarde la base SQLite existante (`backup_db`) ;
4. installe les dépendances (`requirements.txt`) ;
5. applique les migrations et synchronise les rôles système (`sync_roles`) ;
6. collecte les fichiers statiques (`collectstatic`) ;
7. lance `check --deploy` ;
8. redémarre l'application (`tmp/restart.txt`).

Options : `SKIP_PIP=1` (pas de réinstallation des dépendances),
`SKIP_BACKUP=1`, `VENV_ACTIVATE=/chemin/bin/activate`.

### Compte administrateur

```bash
python manage.py createsuperuser
```

Ce compte est l'administrateur de la plateforme : il crée les établissements,
les comptes et les rôles **par l'API** (il n'y a pas d'interface
d'administration Django).

### Données de démonstration (facultatif)

Sur un serveur de test uniquement :

```bash
python manage.py seed_demo
```

Les comptes créés partagent un mot de passe public (`123456789`) : le serveur
étant accessible en ligne, changez ces mots de passe ou supprimez les données
(`seed_demo --reset` les recrée) avant d'y saisir des données réelles.

## 6. Vérifications

- `https://api.example.com/` : page d'accueil (nom, version, environnement) ;
- `https://api.example.com/api/public/app-info/` : informations en JSON
  (dont `logo_url`, `symbol_url` et `favicon_url`) ;
- `https://api.example.com/api/docs/` : Swagger ;
- connexion : `POST /api/auth/login/` avec le compte administrateur.

## 7. Mises à jour

```bash
source /home/COMPTE/virtualenv/CGA_Scholar/3.12/bin/activate
cd ~/CGA_Scholar
git pull
bash scripts/deploy.sh
```

### Mise à jour du 08/12/2026 (retours du test du 07/12)

Trois migrations sont appliquées par `scripts/deploy.sh` :

- `core.0005` : libellé lisible des entrées d'audit ; une seule demande
  d'extourne ou de suppression en attente par pièce (les doublons existants
  sont annulés) ;
- `saas.0016` : retrait des permissions financières du rôle Directeur
  (définition globale et adaptations par établissement) ;
- `treasury.0009` : montant imputé sur la dette pour chaque paiement d'élève ;
  les paiements existants en CDF sur une dette en USD sont convertis au taux
  de change disponible.

Domaine de l'API : `api.b-shule.com` (`DJANGO_ALLOWED_HOSTS`,
`CSRF_TRUSTED_ORIGINS`). Ajouter `EMAIL_TIMEOUT` et `EMAIL_ASYNC` au `.env` du
serveur s'ils manquent (valeurs par défaut correctes).

Avec **Git Version Control** : *Manage* → *Pull or Deploy* → **Update from
Remote**, puis **Deploy HEAD Commit**, qui exécute `.cpanel.yml`, donc
`scripts/deploy.sh`. Ce mode suppose que le dépôt est aussi la racine de
l'application (section 3.2). En cas d'échec, lancez le script depuis le
Terminal pour voir les messages.

## 8. Sauvegardes

`python manage.py backup_db` copie la base à chaud (cohérente même pendant
l'utilisation), vérifie la copie et conserve les `BACKUP_KEEP` plus récentes
(14 par défaut) dans `BACKUP_DIR` (par défaut `cgascholar_data/backups`).

Tâche planifiée quotidienne (cPanel → **Cron Jobs**, par exemple chaque jour à
2 h) :

```bash
cd /home/COMPTE/CGA_Scholar && /home/COMPTE/virtualenv/CGA_Scholar/3.12/bin/python manage.py backup_db >> /home/COMPTE/cgascholar_data/logs/backup.log 2>&1
```

Téléchargez régulièrement une sauvegarde hors du serveur (File Manager ou
sauvegarde cPanel).

**Restaurer** une sauvegarde :

```bash
cd ~/CGA_Scholar
python manage.py backup_db --label avant-restauration      # copie de l'état actuel
cp ~/cgascholar_data/backups/db-AAAAMMJJ-HHMMSS.sqlite3 ~/cgascholar_data/db.sqlite3
rm -f ~/cgascholar_data/db.sqlite3-wal ~/cgascholar_data/db.sqlite3-shm
touch tmp/restart.txt
```

## 9. Dépannage

| Symptôme | Cause probable et solution |
|---|---|
| Erreur 500 au démarrage | Lire `cgascholar_data/logs/passenger.log`, `errors.log` et `django.log`. Lancer `python manage.py check` dans l'environnement virtuel. |
| `ImproperlyConfigured: DJANGO_SECRET_KEY must be set` | `.env` absent ou clé manquante. |
| `Bad Request (400)` | Domaine absent de `DJANGO_ALLOWED_HOSTS`. |
| `Missing staticfiles manifest entry` | `python manage.py collectstatic --noinput`, puis redémarrer. |
| Erreur CSRF ou CORS depuis le frontend | Vérifier `CSRF_TRUSTED_ORIGINS`, `CORS_ALLOWED_ORIGINS`, `FRONTEND_URL` (avec `https://`). |
| `database is locked` | Rare grâce au mode WAL ; augmenter `SQLITE_TIMEOUT`. Si fréquent, c'est le signal du passage à MySQL. |
| Erreur `504` (≈ 25 s) sur la création de compte, une demande de sortie ou d'annulation | Envoi d'e-mail bloquant : vérifier `EMAIL_ASYNC=True` et `EMAIL_TIMEOUT`, puis les paramètres SMTP. Les échecs d'envoi sont inscrits dans `django.log` (« Envoi de l'e-mail … impossible ») sans faire échouer la requête. |
| `unable to open database file` | Le dossier de la base doit exister et être accessible en écriture par le compte (SQLite crée des fichiers `-wal` et `-shm` à côté). |
| Logos non affichés | `MEDIA_ROOT` et `SERVE_MEDIA=True` ; le fichier doit exister dans `MEDIA_ROOT`. |
| Les modifications du code ne sont pas prises en compte | `touch tmp/restart.txt` (ou *Restart* dans Setup Python App). |
| Redirections HTTPS en boucle | Vérifier le certificat ; en dernier recours `SECURE_SSL_REDIRECT=False` (le domaine doit alors forcer HTTPS côté cPanel). |

## 10. Plus tard : passage à MySQL

Quand l'application quittera la phase de test : créer la base et
l'utilisateur dans **MySQL Databases**, renseigner `DB_ENGINE=django.db.backends.mysql`,
`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST=localhost`, puis migrer et
transférer les données (`dumpdata` / `loaddata`). `backup_db` ne gère que
SQLite : utiliser ensuite les sauvegardes MySQL de cPanel.
