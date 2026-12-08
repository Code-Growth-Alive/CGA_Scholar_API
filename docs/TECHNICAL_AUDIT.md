# Audit technique — B-Shule

## Résumé exécutif

B-Shule est un backend Django/DRF multi-établissements qui expose des API
pour l'administration scolaire, les présences, les frais, la trésorerie, la
paie, la synchronisation et les imports CSV. Le dépôt ne contient pas
d'application frontend ; les documents PDF sont à produire par le client.

Les principales limites opérationnelles sont l'absence de client offline, la
nécessité de vérifier l'isolation tenant pour chaque nouvel endpoint, et
l'absence de preuve de déploiement sur un environnement de production. Les
conclusions de cet audit décrivent le code et les tests du dépôt ; elles ne
valent pas certification indépendante.

## Périmètre et méthode

- Lecture des applications Django, des routes, services, modèles, sérialiseurs,
  permissions et configurations.
- Revue des documents d'architecture, d'API et de sécurité par rapport aux
  implémentations.
- Exécution des tests backend et de la validation du schéma OpenAPI ; les
  résultats exacts sont indiqués dans la section **Validation** après exécution.
- Hors périmètre : audit d'infrastructure hébergée, test de pénétration,
  charge/volume, frontend, navigateur réel et analyse indépendante des
  dépendances.

## Stack constatée

- Django 5+, Django REST Framework, SimpleJWT avec renouvellement et révocation,
  `django-filter` et `drf-spectacular`.
- Base par défaut SQLite. La configuration alternative est ciblée MySQL via
  `DB_ENGINE=django.db.backends.mysql` et PyMySQL ; aucun support générique de
  l'ensemble des moteurs Django n'est revendiqué.
- Authentification JWT et session ; les API privées exigent une authentification
  et appliquent des permissions selon le rôle et la ressource.
- Déploiement WSGI par Passenger disponible dans le dépôt. Le reverse proxy,
  TLS, sauvegardes, CI et supervision doivent être configurés et validés par
  l'exploitant.
- OpenAPI et Swagger UI sont exposés par `/api/schema/` et `/api/docs/`.

## Constats par domaine

| Domaine | Capacité actuelle | Limites et suivi |
|---|---|---|
| Multi-établissements | Base partagée, sélection du périmètre, filtrage applicatif et validations d'écritures dans les vues concernées. | Pas de RLS ni de contrainte composite garantissant toutes les relations inter-écoles. Vérifier chaque endpoint et service nouveau par des tests d'accès croisé. |
| Rôles | Permissions backend et restrictions explicites, notamment pour le caissier et l'administration de plateforme. | Les matrices documentaires sont des résumés ; les droits doivent être vérifiés au niveau de chaque action et membership. |
| Finance | Transactions, idempotence par école, règles et écritures d'affectation, extournes et rapport de répartition. | Le partage 60/40 est une règle initiale, pas une constante générale. Vérifier concurrence, arrondis et rapprochement sur le moteur de production. |
| Synchronisation | Change log, téléchargement incrémental, appareils, lots idempotents, conflits et statuts par ligne. | Aucun client frontend ; suppressions entrantes non prises en charge ; charge utile complète entrante non conservée dans `SyncInboundRecord`. |
| Imports | CSV avec aperçu, erreurs ligne par ligne, correction et commit partiel. | XLSX, gabarits téléchargeables et exécution asynchrone non disponibles. |
| API / Swagger | Schéma OpenAPI généré ; résumés, descriptions et tags des opérations rendus en français. | Les identifiants de chemins, champs et énumérations restent en anglais, conformément au contrat. Valider le schéma après toute évolution des routes. |
| Sécurité HTTP | Configuration d'en-têtes, CSP, cookies de session, paramètres TLS/HSTS et throttling. | Valeurs effectives dépendantes de la configuration de déploiement et du proxy ; ajuster/tester CSP et CORS avec le frontend avant mise en production. |
| Frontend et PDF | Guide d'intégration API, sécurité, finance, imports, synchronisation et paramètres de documents. | Aucun frontend, stockage offline local ou moteur PDF n'est fourni par ce dépôt. |

## Architecture et exploitation

Le système utilise une base commune et une isolation principalement applicative.
Les modèles peuvent être liés directement à une école ou indirectement par
leurs relations. `SchoolScopedViewSetMixin` filtre les querysets et valide les
écritures des vues qui l'utilisent ; les appels ORM directs ou les endpoints
personnalisés doivent effectuer leurs propres contrôles. Voir
[`DATABASE_ARCHITECTURE.md`](DATABASE_ARCHITECTURE.md).

SQLite reste la configuration par défaut. Le verrouillage des compteurs et les
scénarios de concurrence doivent être évalués avec le moteur réellement déployé.
Les fichiers de déploiement Passenger et la configuration des logs sont des
artefacts disponibles, pas la preuve que TLS, restauration de sauvegardes ou
CI ont été mis en service.

## Risques et actions recommandées

1. Construire le frontend en suivant
   [`FRONTEND_INTEGRATION.md`](FRONTEND_INTEGRATION.md) et
   [`OFFLINE_FIRST_ARCHITECTURE.md`](OFFLINE_FIRST_ARCHITECTURE.md).
2. Ajouter des tests d'autorisation inter-écoles pour chaque ressource,
   méthode d'écriture et action personnalisée.
3. Tester le moteur de production, la concurrence de numérotation, les
   migrations, les sauvegardes et une restauration complète.
4. Finaliser reverse proxy TLS, CORS, CSP, secrets et politique de conservation
   des journaux dans l'environnement de déploiement.
5. Ajouter des tests navigateur, synchronisation multi-appareils et charge
   lorsque le frontend et l'environnement de staging existeront.
6. Consulter [`REQUIREMENTS_TRACEABILITY.md`](REQUIREMENTS_TRACEABILITY.md)
   pour l'état exigence par exigence.

## Validation

Validation exécutée dans l'environnement de développement (08/12/2026) :

- `python manage.py test` : **179 tests réussis**, dont les tests de
  non-régression des retours du test du 07/12/2026
  (`main/tests_test_feedback.py` : e-mails non bloquants, paiement en CDF sur
  une dette en USD, règles de l'école, copie des barèmes, abonnement sans fin,
  journal d'audit, extourne unique, directeur sans finances).
- Test ciblé de création d'élève avec l'établissement sélectionné : réussi.
- `python manage.py spectacular --validate` : terminé sans erreur.
- `git diff --check` : réussi après les corrections documentaires.

Ces tests ne couvrent pas les environnements de production, les parcours
frontend ou les navigateurs réels.
