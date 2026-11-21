# Feuille de route d'implémentation

## Statut global
| Phase | Objectif | Statut |
|---|---|---|
| 1. Audit | Cartographier stack, modèles, API, sécurité, finance, tests | Terminé |
| 2. Architecture | Choisir multi-tenant, offline-first, sync, sécurité | Terminé (`SYSTEM_ARCHITECTURE.md`) |
| 3. Documentation | 7 documents de référence | Terminé |
| 4.1 Finance | Moteur d'affectation, ledger, rapprochement | Terminé |
| 4.2 RBAC / tenant | Isolation fail-closed, rôles, caissiers | Terminé |
| 4.3 Sync / plateforme | Change log, lots, conflits, endpoints super-admin/publics | Terminé |
| 4.4 Import en masse | CSV, aperçu, correction, commit, historique | Terminé |
| 4.5 Sécurité HTTP | Headers, cookies, throttles | Terminé |
| 4.6 Offline-first | Contrat backend ; client à créer | Terminé côté API |
| 9. Tests | 84 tests existants + 8 nouveaux | Terminé |
| 5. Déploiement | Gunicorn, WhiteNoise, env Production, pilote PostgreSQL | Prêt (reverse proxy/CI à valider chez l'hébergeur) |

## Ce qui a été livré
- Isolation multi-établissement vérifiée sur lecture et écriture, avec refus sécurisé si aucun périmètre.
- Contrôle central des rôles : seul `cga_admin` attribue un rôle ; caissier limité au paiement élève et à la lecture de référentiels.
- Ledger d'affectation : règle 60/40, écritures immuables, extournes, rapport de rapprochement.
- Idempotence des transactions par corps ou header.
- Synchronisation incrémentale et idempotente avec conflits visibles.
- Imports CSV avec validation, correction et commit partiel.
- Endpoints super-admin et endpoints publics en lecture seule.
- Documentation et tests de non-régression.

## Prochaines étapes recommandées
1. Renseigner `.env.example` (PostgreSQL, secrets, origines frontend, SMTP) et fournir ces variables à l'hébergeur.
2. Terminer le reverse proxy TLS et activer les sauvegardes automatiques chiffrées.
3. Mettre en place CI (lint, tests, migrations, scan de dépendances) et un environnement de staging.
4. Développer le client offline-first conforme à `OFFLINE_FIRST_ARCHITECTURE.md`.
5. Ajuster `SECURITY_CSP` et `CORS_ALLOWED_ORIGINS` au domaine du frontend.
6. Réaliser un test de charge sur `/sync/upload/` et `/finance/revenue-allocation/`.

## Critères d'acceptation
- Aucun test ne peut lire ou écrire une donnée d'un autre établissement.
- Un caissier ne peut ni créer de caisse, ni modifier des frais, ni accéder aux rapports financiers sensibles.
- Deux appels avec la même clé d'idempotence produisent une seule transaction et un seul jeu d'allocations.
- Un lot de synchronisation rejoué ne duplique aucune donnée et aucun conflit n'est masqué.
- Un import CSV partiel conserve les motifs d'erreur ligne par ligne.
