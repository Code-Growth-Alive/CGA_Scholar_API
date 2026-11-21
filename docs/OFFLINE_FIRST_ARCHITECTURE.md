# Architecture hors ligne et synchronisation

## État actuel et périmètre

Le dépôt contient le backend Django et ses routes de synchronisation, mais ne
contient aucun frontend, PWA, service worker ou base locale. La capacité hors
ligne décrite ici est donc un **contrat d'intégration et une architecture
cible**, pas une fonctionnalité cliente déjà livrée.

Le serveur demeure l'autorité pour les identifiants, les permissions, les
révisions, la numérotation des transactions, l'approbation et le rapprochement
financier.

## Capacités présentes dans l'API

- Téléchargement incrémental par `GET /api/sync/changes/?since=<cursor>`.
- Envoi de lots via `POST /api/sync/upload/`, avec identifiants de lot et de
  changement fournis par le client.
- Déduplication d'un lot par `(school, batch_id)` et d'une modification par
  `(school, client_uuid)`.
- Détection de conflits de mise à jour par `server_id` et `base_revision`.
- Résultat durable par ligne : `APPLIED`, `CONFLICT` ou `REJECTED`.
- Enregistrement d'appareils, consultation du statut et historique des 50
  derniers lots.

Le serveur accepte les écritures entrantes pour `student`, `attendance.line`
et `transaction`. Les opérations entrantes permises sont `create` et `update` ;
la suppression hors ligne n'est pas prise en charge. La liste de modèles dont
les changements sont publiés est plus large : élèves, classes, personnel,
séances et lignes de présence, rubriques et dettes, caisses, transactions,
affectations, fiches de paie et années scolaires.

## Modèle de données local recommandé

Le futur client doit disposer des composants suivants :

1. Une base locale persistante contenant uniquement les données nécessaires au
   rôle et à l'établissement sélectionnés.
2. Une outbox durable pour les créations et modifications non synchronisées.
3. Un curseur de téléchargement distinct pour chaque établissement.
4. Un UUID stable (`client_uuid`) par modification et un `batch_id` stable par
   lot à réessayer.
5. Un état par ligne : en attente, en cours, appliqué, conflit ou rejeté.

```mermaid
flowchart LR
  Serveur[API Django] -->|GET changes depuis le curseur| Adaptateur[Adaptateur de synchronisation]
  Adaptateur --> BaseLocale[(Base locale)]
  BaseLocale --> Outbox[Outbox durable]
  Outbox -->|POST upload avec batch_id| Adaptateur
  Adaptateur -->|Résultat par ligne| Conflits[Écran de résolution]
  Conflits --> BaseLocale
```

Le client doit appliquer un changement téléchargé de manière transactionnelle
dans sa base locale, puis seulement enregistrer le nouveau curseur. En cas
d'erreur pendant l'application, conserver l'ancien curseur et recommencer sans
perdre les données locales.

## Téléchargement incrémental

`GET /api/sync/changes/` accepte `since` (défaut `0`), `limit` (défaut `200`,
maximum `500`) et un filtre facultatif `entity`. La réponse contient :

```json
{
  "changes": [],
  "next_cursor": 123,
  "has_more": false
}
```

Le curseur s'appuie sur l'identifiant de changement de l'école et doit être
traité comme opaque et monotone par le client. Persister le curseur après
application locale réussie. Ne pas avancer le curseur global depuis une réponse
filtrée par `entity`, sauf si le client maintient des curseurs indépendants par
entité.

Une suppression distante est représentée par un changement dont l'opération
est `delete`. Le client doit supprimer ou archiver localement l'enregistrement
selon ses besoins métier et conserver un tombstone si une modification locale
en attente pourrait le ressusciter.

## Envoi de modifications et retries

Exemple de création d'élève :

```json
{
  "batch_id": "uuid-stable-du-lot",
  "device_id": "uuid-optionnel-de-l-appareil",
  "changes": [
    {
      "client_uuid": "uuid-stable-de-la-modification",
      "entity": "student",
      "operation": "create",
      "payload": {
        "username": "eleve-hors-ligne",
        "first_name": "Aline",
        "last_name": "Test"
      }
    }
  ]
}
```

- Créer un UUID par modification et ne pas le changer lors d'un retry.
- Garder le même `batch_id` lorsque le client n'a pas reçu de réponse et
  recommence le même envoi. Un identifiant de lot déjà enregistré renvoie le
  résultat initial ; un nouveau contenu envoyé avec ce même identifiant ne
  remplace pas le lot initial.
- Pour une modification, fournir l'identifiant serveur (`server_id`) et la
  révision locale de base (`base_revision`). En cas de conflit, conserver les
  deux versions et demander une résolution explicite.
- Une modification rejetée doit être corrigée avant un nouvel envoi. Utiliser
  un nouveau `client_uuid` pour cette nouvelle tentative logique.
- Les données du payload ne sont pas conservées intégralement dans
  `SyncInboundRecord`. Garder les données non acquittées dans l'outbox locale
  jusqu'à la confirmation.

## Paiements hors ligne

Les paiements hors ligne exigent une prudence particulière :

1. Créer une écriture dans l'outbox avec un identifiant client unique ; ne pas
   la présenter comme comptabilisée.
2. Envoyer une création d'entité `transaction` avec la caisse, l'élève, la
   rubrique, le montant et la devise. Le serveur impose le type
   `STUDENT_PAYMENT`, l'établissement et le numéro de transaction.
3. Le serveur crée la transaction avec le statut `PENDING_APPROVAL`. Aucun
   montant n'est comptabilisé dans le solde de caisse et aucune affectation
   financière n'est créée avant approbation.
4. Afficher l'identifiant serveur et le statut renvoyés ; rafraîchir la
   transaction après l'approbation pour afficher le statut final.
5. En cas de conflit ou de rejet, garder l'opération et son motif visibles.

Ne pas calculer côté client les soldes définitifs ou les allocations 60/40.
L'API en ligne `POST /api/transactions/` a un parcours distinct : il crée une
transaction comptabilisée, applique la clé d'idempotence et déclenche
l'affectation selon la règle active.

## Résolution des conflits

Le serveur renvoie `CONFLICT` lorsque la révision courante est supérieure à la
`base_revision` fournie. Politique cliente recommandée :

- ne pas écraser automatiquement la valeur serveur ;
- télécharger la dernière version, la comparer à la version locale et
  présenter les valeurs divergentes ;
- faire choisir ou confirmer la fusion par un utilisateur autorisé ;
- soumettre la correction comme une nouvelle opération basée sur la dernière
  révision serveur.

Les transactions, allocations et fiches de paie sont traitées comme des entités
immuables pour les modifications entrantes. Une correction financière passe
par le parcours métier autorisé d'extourne, pas par une mise à jour locale.

## Sécurité des données clientes

- Isoler localement les données par compte et établissement ; purger les caches
  lorsqu'un compte est déconnecté ou qu'un accès est révoqué.
- Chiffrer les données persistantes lorsque la plateforme cliente le permet,
  appliquer un verrouillage local et minimiser les champs mis en cache.
- Sur navigateur, ne pas conserver durablement les jetons dans `localStorage`.
  L'API renvoie actuellement les JWT dans le corps de la réponse ; une
  application web doit définir avec le backend un stockage adapté (par exemple
  une couche serveur/BFF ou une stratégie mémoire avec réauthentification).
  Sur mobile natif, utiliser Keychain/Keystore.
- Ne pas mettre en cache les rapports financiers complets ni les données d'une
  école non autorisée.
- Continuer à appliquer les contrôles de rôle et de tenant côté serveur ; une
  permission mémorisée dans le client peut être périmée hors ligne.

## Limites de plateforme et tests futurs

Le dépôt ne fournit pas de synchronisation en arrière-plan côté navigateur.
L'exécution périodique, les notifications de reconnexion et Background Sync
diffèrent selon les navigateurs et peuvent être suspendus par le système.
Prévoir un bouton de synchronisation et une reprise au premier plan ; traiter
Background Sync comme une optimisation facultative.

Lorsque le client sera développé, ajouter des tests couvrant au minimum :

- une coupure réseau avant, pendant et après l'envoi d'un lot ;
- le retry du même lot après une réponse perdue ;
- un changement distant supprimé pendant qu'une édition locale est en attente ;
- deux appareils modifiant le même enregistrement ;
- le rejeu d'un paiement, l'approbation et l'affectation une seule fois ;
- la révocation d'un membership et la purge des données locales de l'école ;
- une migration ou corruption de la base locale sans perte silencieuse de
  l'outbox.
