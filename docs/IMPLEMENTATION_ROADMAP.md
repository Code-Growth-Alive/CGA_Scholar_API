# Feuille de route de livraison — B-Shule

## État de livraison

| Domaine | État | Définition du périmètre |
|---|---|---|
| Cartographie et architecture | Documenté | Architecture backend, base de données, limites multi-établissements et déploiement décrits dans les documents de référence. |
| API et schéma | Implémenté côté backend | Opérations exposées dans OpenAPI ; libellés, résumés, descriptions et tags Swagger en français. Les chemins et clés JSON restent inchangés. |
| Finance et trésorerie | Backend disponible | Transactions, idempotence, affectations, extournes et rapport. Paramètres et règles restent à confirmer par les responsables métier. |
| Rôles et périmètre tenant | Backend disponible, couverture à poursuivre | Contrôles présents dans les vues ; l'isolation n'est pas garantie par RLS/contraintes SQL uniformes. Continuer les tests d'accès croisé. |
| Synchronisation | API serveur disponible | Téléchargement incrémental, upload de lots, déduplication et conflits ; le client offline-first n'est pas livré. |
| Import en masse | CSV disponible | Aperçu, validation, correction et commit partiel ; Excel, gabarits et traitements asynchrones ne sont pas livrés. |
| Frontend et génération PDF | À développer | Le guide d'intégration frontend est fourni ; l'application, les écrans et le moteur de rendu PDF restent à réaliser. |
| Documentation et exigences | Documenté | Guides API, architecture, sécurité, frontend et matrice de traçabilité disponibles sous `docs/`. |
| Tests et qualité | Validé côté backend | Suite de 179 tests et validation du schéma OpenAPI exécutées ; le détail et les limites sont consignés dans `TECHNICAL_AUDIT.md`. |
| Déploiement de production | À valider chez l'exploitant | Configuration WSGI disponible ; reverse proxy TLS, secrets, base de données, sauvegardes, supervision et CI à mettre en place et tester. |

## Capacités livrées côté backend

- Sélection d'établissement actif et périmètre d'accès selon les memberships.
- Permissions par rôle et restriction du caissier sur les écritures disponibles.
- Création de transactions, clé d'idempotence, numérotation serveur, affectation
  financière et parcours d'extourne.
- Paiements reçus par synchronisation enregistrés en attente d'approbation,
  sans affectation avant approbation.
- API de synchronisation incrémentale, lots et résultats par ligne.
- Import CSV avec aperçu, corrections, commit partiel et historique.
- Routes de plateforme et d'informations publiques décrites dans le schéma.
- En-têtes HTTP, paramètres de session, CSP et throttling configurables.
- Corrections issues du test de bout en bout du 07/12/2026 (tâches backend
  B1 à B9 du rapport de test) : e-mails envoyés en arrière-plan,
  conversion des paiements dans la devise de la dette, règles de l'école,
  copie des barèmes, abonnement sans date de fin, journal d'audit complet et
  lisible, une seule demande d'extourne par pièce, directeur sans accès aux
  finances. Les tâches frontend F1 à F15 restent à traiter côté client.

## Plan de travail restant

### Priorité 1 — Livrer le client fonctionnel

1. Construire l'authentification, le choix d'établissement et les écrans selon
   [`FRONTEND_INTEGRATION.md`](FRONTEND_INTEGRATION.md).
2. Implémenter les vues par rôle et tester les refus d'accès ; ne pas considérer
   les contrôles d'interface comme une frontière de sécurité.
3. Implémenter la caisse avec idempotence et affichage distinct des paiements
   comptabilisés et en attente d'approbation.
4. Implémenter la persistance locale, l'outbox et la reprise réseau si le mode
   offline-first est requis, conformément à
   [`OFFLINE_FIRST_ARCHITECTURE.md`](OFFLINE_FIRST_ARCHITECTURE.md).
5. Générer les documents frontend à partir des réponses API et des paramètres
   `/api/settings/`.

### Priorité 2 — Vérifier l'environnement d'exploitation

1. Choisir et configurer le moteur de base, puis exécuter migrations et tests
   sur ce moteur.
2. Configurer TLS au reverse proxy, `ALLOWED_HOSTS`, origines CORS/CSRF, CSP et
   les secrets depuis un gestionnaire adapté.
3. Mettre en place des sauvegardes chiffrées, effectuer une restauration
   d'essai et définir la rétention des journaux.
4. Ajouter une CI exécutant les tests, les contrôles de migrations et la
   validation OpenAPI.
5. Tester concurrence des numéros, charge API et synchronisation en staging.

### Priorité 3 — Compléter les parcours de données

- Ajouter XLSX et modèles téléchargeables si l'exigence métier est confirmée.
- Ajouter le traitement asynchrone des imports longs et un état de progression
  si les volumes le justifient.
- Ajouter les formulaires publics ou demandes d'onboarding seulement après
  définition des champs, du consentement et du processus de traitement.
- Compléter les tests de sécurité tenant et les scénarios réels multi-appareils.

## Critères d'acceptation avant production

- Tous les tests d'accès refusent la lecture et l'écriture d'un autre
  établissement, y compris les actions personnalisées.
- Une répétition d'un paiement avec la même clé ne crée pas de doublon ;
  l'état affiché correspond à l'état renvoyé par le serveur.
- Les paiements synchronisés restent non comptabilisés jusqu'à approbation.
- Un retry de synchronisation ne duplique pas les données et les conflits sont
  affichés avec leur issue.
- Les imports affichent les erreurs et réussites par ligne sans laisser croire
  qu'un commit partiel est atomique.
- Une sauvegarde de production est restaurée avec succès en environnement
  isolé.
- Le schéma OpenAPI valide et le frontend consomme le contrat de l'environnement
  ciblé.

## Documents de référence

- [`REQUIREMENTS_TRACEABILITY.md`](REQUIREMENTS_TRACEABILITY.md) — exigence,
  couverture et écart.
- [`TECHNICAL_AUDIT.md`](TECHNICAL_AUDIT.md) — constats et résultats de
  validation.
- [`SECURITY_AUDIT.md`](SECURITY_AUDIT.md) — contrôles et risques résiduels.
- [`API_DOCUMENTATION.md`](API_DOCUMENTATION.md) — routes et conventions.
