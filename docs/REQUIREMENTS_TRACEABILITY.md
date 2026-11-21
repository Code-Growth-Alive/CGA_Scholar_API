# Matrice de traçabilité des exigences

## Objet

Cette matrice compare les exigences du document source
[`prompt_update.md`](../prompt_update.md) à l'implémentation constatée dans le
dépôt. Elle distingue les fonctions présentes dans le backend des fonctions
qui nécessitent encore un frontend, une configuration d'hébergement ou une
validation opérationnelle. Les **11 exigences numérotées** de la source sont
chacune représentées ci-dessous ; les principes de la section 11 sont ensuite
vérifiés individuellement. Une route ou un modèle existant ne signifie pas que
tout le parcours utilisateur est livré.

### Légende

- **Partiel** : une partie du besoin existe ; les limites sont indiquées.
- **Non livré** : le dépôt ne contient pas l'implémentation correspondante.
- **À valider** : dépend d'une configuration ou d'un test d'environnement non
  couvert par les tests unitaires/API.

## Couverture par exigence

| # | Exigence source | État vérifié | Éléments livrés et écarts constatés |
|---|---|---|---|
| 1 | Gestion financière, allocations de recettes et intégrité comptable | **Partiel** | Modèles `Transaction`, `Allocation` et `AllocationRule`, idempotence par école, règles paramétrables, écritures d'affectation, extournes et rapport `/api/finance/revenue-allocation/` (collecté, affecté, dépensé, restant, compte et rapprochement). La règle 60/40 est une valeur initiale pour les frais scolaires, pas une constante générale. Le backend expose le rapport, mais le tableau frontend demandé n'est pas livré ; le rapprochement sur le moteur de production reste à valider. |
| 2 | Architecture multi-écoles et isolation des tenants | **Partiel** | La décision de base partagée et le périmètre applicatif sont documentés, avec `school_id` direct ou résolu par relation, sélection d'école et tests ciblés. Il n'existe pas de politique RLS ou de contrainte SQL composite uniforme. Le dépôt ne fournit pas de benchmark comparant coût, performance et capacité à grande échelle ; aucune migration vers une base dédiée par école n'est livrée. |
| 3 | API de synchronisation fiable | **Partiel** | Téléchargement incrémental, upload, curseurs, appareils, lots, UUID clients, base de révision, déduplication, conflits, retry et résultats par ligne sont disponibles et documentés. Le client hors ligne n'existe pas. Les suppressions entrantes ne sont pas acceptées et le payload entrant complet n'est pas conservé dans `SyncInboundRecord` ; le client doit garder son outbox. |
| 4 | RBAC et rôle caissier | **Partiel** | Permissions backend par rôle et périmètre ; recherche limitée d'élèves/classes, création de paiements et accès en lecture aux ressources autorisées. Les rapports financiers sensibles et la configuration sont réservés. Aucun frontend n'est inclus ; le parcours complet du caissier, l'historique qu'il peut consulter et la matrice métier restent à valider action par action. |
| 5 | API super-administrateur et API de landing page | **Partiel** | Routes pour statistiques, utilisateurs, responsables, forfaits, activité et activation/initialisation d'écoles ; routes publiques de consultation des écoles actives et forfaits. Le formulaire de contact/onboarding public n'est pas livré. La couverture d'une vue globale de synchronisation et de toutes les configurations institutionnelles n'est pas démontrée ; aucun frontend public n'est inclus. |
| 6 | Saisie et correction en masse | **Partiel** | Import CSV avec aperçu, validation par ligne, correction/revalidation, commit partiel et historique pour élèves, personnel et dettes. Pas de prise en charge Excel, de modèle téléchargeable, d'import de classes/écoles, ni de traitement asynchrone ou de progression de tâche. La possibilité de commit partiel doit être clairement affichée par le client. |
| 7 | Architecture offline-first | **Partiel — backend seulement** | Contrat d'API et change log disponibles ; parcours cible documenté. Aucun frontend, IndexedDB, Service Worker, cache applicatif, outbox cliente ou synchronisation en arrière-plan n'est présent. Compatibilité navigateur et protection des données hors ligne restent à concevoir et tester. |
| 8 | En-têtes HTTP, sessions et audit de sécurité | **Partiel / à valider en déploiement** | Middleware d'en-têtes, CSP configurable, `X-Frame-Options`, `nosniff`, `Referrer-Policy`, `Permissions-Policy`, cookies de session HttpOnly/SameSite, paramètres HTTPS et throttling présents. Les contrôles applicatifs sont examinés, mais SQLi/XSS, upload, CSRF, exposition sensible, proxy et audit indépendant ne sont pas validés exhaustivement ; voir `SECURITY_AUDIT.md`. |
| 9 | Tests et assurance qualité | **Partiel** | Les 102 tests backend et la validation OpenAPI ont réussi pour cette révision. Aucun test frontend n'est possible ici ; les tests de charge, navigateur hors ligne, navigateur réel et déploiement ne sont pas fournis. |
| 10 | Découverte, proposition d'architecture, implémentation et documentation | **Partiel** | Audit du code et documents d'architecture/API/sécurité réalisés ; améliorations backend ciblées, tests et documentation effectués. Pas de frontend livré. Les migrations, CI, déploiement, tests de production et processus de proposition/validation formelle d'architecture restent des tâches opérationnelles. |
| 11 | Principes d'ingénierie non négociables | **Partiel / obligations continues** | Les 12 principes sont listés individuellement ci-dessous. La sécurité inter-écoles, l'intégrité financière et l'absence de perte offline ne sont pas garanties pour tous les parcours ; elles nécessitent encore couverture complète et validation du futur client. |

## Vérification des sous-exigences

### Finance

- **Présent côté API :** enregistrement de paiements, affectation configurable,
  clé d'idempotence, numérotation serveur, extourne et rapport financier.
- **À compléter :** interfaces et filtres du tableau demandé, validation métier
  des colonnes à afficher et test de rapprochement contre les comptes de
  production.
- **Règle importante :** les transactions standard sont comptabilisées lors de
  leur création ; les transactions reçues par synchronisation sont
  `PENDING_APPROVAL` et ne sont pas affectées avant approbation.

### Données multi-écoles

- **Présent :** base partagée, membership, sélection d'école, filtres de vues et
  contrôles ponctuels des clés étrangères.
- **Limite :** les modèles n'ont pas tous une colonne `school` directe et les
  validations sont majoritairement applicatives. Les appels ORM directs et les
  endpoints personnalisés requièrent une revue explicite.
- **À compléter :** couverture de tests d'accès croisé pour chaque ressource et
  chaque action d'écriture.

### Synchronisation et intégrité des données

- **Présent :** pagination incrémentale, `batch_id`, `client_uuid`,
  `base_revision`, résultats de traitement et état serveur des paiements.
- **Limite :** la charge utile complète d'une ligne rejetée n'est pas stockée
  côté serveur ; le client doit conserver une outbox jusqu'à acquittement.
- **À compléter :** client natif/web, persistance du curseur, reprise réseau,
  résolution utilisateur des conflits et tests multi-appareils.

### Imports

- **Présent :** trois catégories CSV, aperçu, validation, correction des lignes
  non importées, commit par ligne et historique.
- **Non livré :** XLSX, gabarits téléchargeables, import de classes ou
  d'établissements et tâches longues en arrière-plan.

### RBAC, administration et sécurité

- **Caissier :** les endpoints backend de recherche d'élèves/classes et de
  paiement sont soumis au rôle et au tenant. La validation métier du périmètre
  des reçus et de l'historique à afficher reste nécessaire.
- **Administration :** des endpoints plateforme existent pour les utilisateurs,
  responsables, statistiques, abonnements, activités et activation d'écoles.
  Les demandes publiques de contact ou d'onboarding ne sont pas présentes.
- **Sécurité :** les paramètres et en-têtes sont documentés ; les tests ne sont
  pas un audit de vulnérabilité complet ni une vérification de production.

### Tests, workflow et principes d'ingénierie

- **Tests exécutés :** 102 tests backend et validation OpenAPI réussis ; aucun
  frontend ne peut être testé dans ce dépôt. Les interruptions réseau,
  multi-appareils, navigateur, charge et déploiement ne sont pas couverts.
- **Workflow :** exploration et documentation effectuées ; les changements
  backend concernés sont testés. Aucun développement frontend ni migration de
  schéma n'a été réalisé dans cette révision.
- **Principes source :**
  1. Pas de reconstruction inutile : respecté.
  2. Pas de suppression non autorisée : respecté pour le périmètre de cette
     révision ; les modifications locales préexistantes ont été préservées.
  3. Pas d'hypothèse métier silencieuse : la règle 60/40 et ses limites sont
     documentées.
  4. Pas d'accès inter-écoles : protections présentes, couverture incomplète à
     poursuivre.
  5. Pas d'autorisation frontend seule : le backend contrôle les opérations ;
     le frontend reste à construire.
  6. Intégrité financière : idempotence, affectations et extournes présentes ;
     concurrence et production restent à vérifier.
  7. Pas de perte offline silencieuse : l'API retourne des résultats par ligne ;
     le client doit conserver une outbox et n'est pas livré.
  8. Changements de schéma compatibles avec migrations : aucune migration n'est
     requise par cette révision ; conserver cette exigence pour les évolutions.
  9. Pas de fonctionnalité déclarée sans preuve : les absences et limites sont
     explicitement indiquées dans les guides.
  10. Maintenabilité et modularité : changements ciblés dans les mécanismes
      existants ; les évolutions futures doivent préserver les conventions.
  11. Conventions de développement : tests backend exécutés ; lint non inclus.
  12. Décisions et compromis documentés : architecture partagée, limites
      applicatives et client offline cible documentés.

## Références d'implémentation

- API et méthodes exposées : [`API_DOCUMENTATION.md`](API_DOCUMENTATION.md) et
  Swagger `/api/docs/`.
- Intégration frontend : [`FRONTEND_INTEGRATION.md`](FRONTEND_INTEGRATION.md)
  et son [guide PDF](FRONTEND_INTEGRATION.pdf).
- Synchronisation : [`OFFLINE_FIRST_ARCHITECTURE.md`](OFFLINE_FIRST_ARCHITECTURE.md).
- Architecture et limites tenant :
  [`DATABASE_ARCHITECTURE.md`](DATABASE_ARCHITECTURE.md).
- Exigences métier source : [`specs.md`](../specs.md) et
  [`prompt_update.md`](../prompt_update.md).
- État de validation et risques :
  [`TECHNICAL_AUDIT.md`](TECHNICAL_AUDIT.md).

