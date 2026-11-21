# Architecture Offline-First

## État actuel
Le dépôt ne contient **aucun** frontend, PWA ou service worker. L'offline-first est donc pris en charge côté API : change log, lots idempotents, conflits explicites et audit. Le client devra être développé séparément selon ce contrat.

## Principe
1. Le serveur reste la source de vérité pour les identifiants, la numérotation, les règles financières et les droits.
2. Le client conserve une copie locale chiffrée des seules données nécessaires à son rôle.
3. Les écritures locales passent par une outbox avec `client_uuid` stable.
4. La synchronisation est incrémentale via `since=cursor` et idempotente via `batch_id`.

## Boucle client
```mermaid
flowchart LR
  LocalDB[(Base locale chiffrée)] --> Outbox[Outbox]
  Outbox --> Upload[POST /sync/upload]
  Download[GET /sync/changes] --> LocalDB
  Upload --> Resultats[Résultats par ligne]
  Resultats --> UI[Interface utilisateur]
```

## Données autorisées hors-ligne
- Référentiels lisibles : élèves (champs limités), classes, rubriques de frais, séances de pointage.
- Écritures autorisées : pointage, création de paiements scolaires.
- **Ne jamais mettre en cache** : rapports de solvabilité, journaux de caisse complets, données financières d'autres écoles, jetons d'accès.

## Règles d'écriture
- Générer un `client_uuid` par modification et le conserver même après conflit.
- Joindre `server_id` et `base_revision` pour toute `update`.
- Pour une création, omettre `server_id`.
- Pour les transactions, fournir `Idempotency-Key` (en-tête) et laisser le serveur calculer le numéro, l'affectation 60/40 et la date de comptabilisation.
- Ne pas réessayer automatiquement une ligne `CONFLICT` : afficher les deux versions et demander une décision utilisateur.
- Une ligne `REJECTED` doit être corrigée dans l'outbox avec un nouveau `client_uuid`.

## Sécurité client
- Stocker les jetons dans un stockage sécurisé (Keychain/Keystore), jamais dans `localStorage`.
- Chiffrer la base locale, verrouiller l'application, purge sur changement de rôle ou de compte.
- Envoyer l'en-tête `Idempotency-Key` et accepter la CSP stricte du serveur.
- Ne jamais se fier à un contrôle front-only : chaque endpoint ré-applique tenant et rôle côté serveur.

## Tests à prévoir côté client
- Perte réseau pendant un upload, puis retry avec le même `batch_id`.
- Deux appareils modifient la même ligne : conflit détecté et visible.
- Paiement hors-ligne rejoué : une seule transaction et deux allocations.
- Changement d'affectation d'un caissier : purge immédiate du cache local.
