# Guide d'intégration frontend

**Public visé :** développeurs web et mobile intégrant B-Shule.  
**API de production :** `https://api.b-shule.com/api`.  
**Contrat de référence :** [Swagger UI](https://api.b-shule.com/api/docs/) et
[`API_DOCUMENTATION.md`](API_DOCUMENTATION.md).  
**État du dépôt :** backend API uniquement ; aucun frontend n'est inclus.

## 1. Démarrer l'intégration

| Environnement | URL de base |
|---|---|
| Production | `https://api.b-shule.com/api` |
| Développement local | `http://localhost:8000/api` |

Swagger, schéma et ReDoc de production :

- Swagger UI : <https://api.b-shule.com/api/docs/>
- Schéma OpenAPI : <https://api.b-shule.com/api/schema/>
- ReDoc : <https://api.b-shule.com/api/redoc/>
- Pas d'administration Django : l'administration (comptes, rôles,
  établissements, forfaits) passe par l'API (`/api/users/`, `/api/roles/`,
  `/api/platform/...`).

En local, lancer le serveur Django, par exemple avec
`python manage.py runserver`.

```text
https://api.b-shule.com/api
```

Fournir la valeur de `VITE_API_BASE_URL` par configuration ; définir
`http://localhost:8000/api` pour un frontend exécuté contre le serveur local.
Ne pas désactiver TLS en production.

Points de référence :

| Besoin | Route ou document |
|---|---|
| Découvrir le schéma | `/api/schema/` |
| Tester les opérations | `/api/docs/` (Swagger UI) |
| Lire les conventions et routes | [`API_DOCUMENTATION.md`](API_DOCUMENTATION.md) |
| Inventaire de chaque méthode, paramètre et réponse | [`API_ENDPOINTS.md`](API_ENDPOINTS.md) |
| Comprendre les champs de réponse | Schémas des composants OpenAPI |
| Configurer les documents imprimés | `GET /api/settings/` |

Les chemins, noms de champs, valeurs d'énumérations et paramètres API sont des
identifiants de contrat : ne pas les traduire dans les requêtes. Les résumés
et descriptions visibles dans Swagger sont en français.

## 2. Client HTTP et authentification

La connexion utilise `POST /api/auth/login/` :

```http
POST /api/auth/login/
Content-Type: application/json

{"email":"utilisateur@exemple.test","password":"..."}
```

La réponse contient `access`, `refresh` et `user`. Envoyer le jeton d'accès
dans les requêtes authentifiées :

```http
Authorization: Bearer <access>
```

Exemple de client TypeScript sans dépendance de framework :

```ts
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "https://api.b-shule.com/api";

export async function apiFetch<T>(
  path: string,
  options: RequestInit = {},
  accessToken?: string,
  schoolId?: number,
): Promise<T> {
  const headers = new Headers(options.headers);
  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (accessToken) headers.set("Authorization", `Bearer ${accessToken}`);
  if (schoolId !== undefined) headers.set("X-School-ID", String(schoolId));

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new ApiError(response.status, body);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    public readonly body: unknown,
  ) {
    super(`Échec de la requête API (${status})`);
  }
}
```

Le code d'exemple illustre les en-têtes et le traitement d'erreur ; il ne
remplace pas la définition complète des types du client à partir d'OpenAPI.
Les requêtes multipart doivent laisser le navigateur définir
`Content-Type` et sa frontière.

### Cycle des jetons

- Utiliser `POST /api/auth/refresh/` avec le jeton `refresh` avant ou après
  l'expiration du jeton d'accès, selon la stratégie du client.
- Le backend configure la rotation du jeton de renouvellement et sa liste de
  révocation après rotation.
- Si le renouvellement échoue, effacer l'état d'authentification local et
  demander une nouvelle connexion.
- Le backend renvoie actuellement les JWT dans le corps JSON ; il ne les
  installe pas dans des cookies HttpOnly. Ne pas placer les jetons dans
  `localStorage`. Une application web doit convenir avec l'équipe backend d'un
  stockage adapté (par exemple un BFF même origine) ; une application native
  doit utiliser Keychain/Keystore.
- Si le client utilise l'authentification de session plutôt que Bearer,
  respecter les cookies et la protection CSRF Django.

## 3. Établissement actif et rôle

Au démarrage, appeler `GET /api/me/`. Lire dans la réponse l'établissement
actif, les memberships et le rôle effectif ; ne pas déduire le rôle uniquement
du JWT ou d'une valeur mise en cache.

Un utilisateur multi-écoles peut choisir son contexte avec :

```http
POST /api/me/active-school/
Authorization: Bearer <access>
Content-Type: application/json

{"school": 12}
```

Le choix peut être envoyé par `X-School-ID` sur les requêtes suivantes. Le
paramètre `active_school` est une autre option pour les clients qui ne peuvent
pas envoyer d'en-tête personnalisé. Le paramètre `school` des listes filtre
les résultats, mais n'élargit jamais les autorisations.

Les contrôles de rôle et de périmètre sont toujours côté serveur. Si le client
reçoit `403`, afficher une action indisponible ou un message utile ; ne pas
réessayer en retirant le périmètre.

Construire les menus et les boutons d'écriture à partir de la liste
`permissions` de `GET /api/me/` (les mêmes codes que ceux vérifiés par l'API),
et non à partir du seul rôle : un rôle peut être adapté par établissement.

## 4. Recherche, listes et pagination

Les listes paginées suivent généralement cette structure :

```json
{
  "count": 42,
  "next": "https://api.b-shule.com/api/students/?page=2",
  "previous": null,
  "results": []
}
```

Utiliser `page` et `page_size` ; le serveur plafonne `page_size` à 100. Les
filtres `search`, `ordering` et les filtres par champs sont spécifiques à
chaque route et apparaissent dans Swagger.

Pour le parcours de caisse, utiliser les vues de lecture limitées au caissier :

- `GET /api/cashier/students/?search=<nom-ou-matricule>`
- `GET /api/cashier/classes/?search=<classe>`
- `GET /api/debts/?student=<id>` pour consulter les dettes accessibles.

Le caissier peut consulter les élèves et classes nécessaires à l'identification
et créer des paiements scolaires. Il ne peut pas modifier les référentiels ou
créer une transaction d'un autre type.

## 5. Parcours de paiement en ligne

1. Obtenir l'établissement actif et l'identifiant de la caisse autorisée.
2. Rechercher l'élève via `/cashier/students/`.
3. Récupérer ses dettes ou rubriques de frais accessibles ; laisser l'API
   valider la cohérence de l'élève, la rubrique, la devise et la caisse.
4. Générer une clé d'idempotence stable pour cette tentative de paiement.
5. Soumettre le paiement et afficher le résultat serveur.

```http
POST /api/transactions/
Authorization: Bearer <access>
X-School-ID: 12
Idempotency-Key: 8bb6f4bd-1f01-4fe2-9b2b-6e9a80bce2ef
Content-Type: application/json

{
  "school": 12,
  "cash_box": 3,
  "type": "STUDENT_PAYMENT",
  "student": 87,
  "fee_item": 4,
  "amount": "125.00",
  "currency": "USD",
  "method": "CASH"
}
```

Le serveur attribue le numéro et comptabilise la transaction. Il renvoie le
même résultat avec `201` pour une répétition ayant la même clé et le même
établissement ; le client doit donc lire l'identifiant renvoyé plutôt que
créer une seconde écriture. Pour les paiements par banque ou mobile money,
fournir une référence. Les erreurs `400`, `403` et `409` doivent être
présentées sans perdre le formulaire saisi.

La règle active détermine les affectations. Le client ne doit jamais calculer
ni enregistrer lui-même les parts 60/40. Une extourne est une action autorisée
avec motif, jamais une suppression frontend.

## 6. Présence et année scolaire

Routes principales :

- `GET/POST /api/attendance/sessions/`
- `GET/POST /api/attendance/lines/`
- `GET/POST /api/attendance/corrections/`
- `GET /api/attendance/reports/?group_by=day|week|month`
- Actions de séance : `mark-all-present`, `validate`, `unlock`.

Les états et les transitions sont imposés par le serveur. Les champs
`status`, `validated_at` et `validated_by` d'une séance ne doivent pas être
modifiés directement par le formulaire ; appeler l'action métier correspondante.
Les changements d'année scolaire, la génération des dettes et les barèmes
utilisent les routes dédiées listées dans Swagger.

## 7. Import CSV

Le processus est en deux temps :

1. Envoyer `kind` et `file` à `POST /api/bulk/imports/`.
2. Afficher `summary`, puis chaque ligne avec `row_number`, `status` et
   `errors`.
3. Corriger les lignes non importées avec
   `PATCH /api/bulk/imports/{id}/rows/{row_number}/`.
4. Revalider l'aperçu, obtenir une confirmation utilisateur, puis appeler
   `POST /api/bulk/imports/{id}/commit/`.
5. Afficher le résultat par ligne et conserver l'historique du travail.

Le format accepté est CSV UTF-8 ; Excel/XLSX et les gabarits téléchargeables ne
sont pas implémentés. Le commit est partiel : les lignes valides sont chacune
traitées dans leur propre transaction. L'interface doit donc afficher
clairement les réussites et échecs et ne pas présenter le job comme atomique.
Les lignes déjà importées ne peuvent plus être corrigées.

## 8. Synchronisation et mode hors ligne

Le client hors ligne est à construire ; suivre
[`OFFLINE_FIRST_ARCHITECTURE.md`](OFFLINE_FIRST_ARCHITECTURE.md). Points
essentiels :

- maintenir une outbox persistante et un curseur par établissement ;
- garder `client_uuid` et `batch_id` inchangés durant un retry ;
- appliquer les téléchargements localement avant de valider le nouveau curseur ;
- conserver les charges utiles jusqu'à la confirmation serveur ;
- traiter les états `APPLIED`, `CONFLICT` et `REJECTED` par ligne ;
- ne pas avancer un curseur global depuis une réponse filtrée par `entity`.

Un paiement hors ligne reçu par `/sync/upload/` est créé en attente
d'approbation. Il ne doit pas être présenté comme un paiement comptabilisé tant
que l'API ne renvoie pas son état final. `GET /api/sync/status/` expose le
dernier identifiant de changement, les appareils et `pending_changes` (nombre
de changements conservés pour l'école, pas un compteur d'acquittement propre à
chaque appareil).

## 9. Erreurs, résilience et observabilité

- Traiter `401` comme une session expirée, `403` comme un refus de permission,
  `404` comme une ressource absente/hors périmètre, `409` comme un conflit
  métier et `429` comme une limite de débit.
- Le corps d'erreur peut être `{ "detail": "..." }` ou un objet de champs dont
  les valeurs sont des tableaux de messages. Ne pas parser uniquement une
  phrase.
- Conserver un identifiant de corrélation `X-Request-ID` reçu du serveur dans
  les journaux client, sans y ajouter de jetons, données biométriques ou
  informations financières inutiles.
- Ajouter un délai d'attente et une politique de retry exponentielle avec
  jitter pour les requêtes idempotentes. Ne pas réessayer automatiquement les
  opérations non idempotentes sans une clé ou un mécanisme de déduplication.

## 10. Documents PDF

Le backend ne génère pas les PDF. Le client doit charger les paramètres
d'établissement dans `GET /api/settings/` et utiliser notamment :
`paper_size`, `paper_width_mm`, `paper_height_mm`,
`show_logo_on_documents`, `document_header` et `document_footer`.

`paper_width_mm` n'est exigée que pour `paper_size = "CUSTOM"` ; pour les
formats standard, envoyer `null` (ou ne pas l'envoyer) : l'API la déduit du
format (A4 210, A5 148, thermique 58 / 80 mm).

Récupérer le logo de l'établissement depuis l'URL renvoyée par l'API (logos de l'application : `logo_url`, `symbol_url` et `favicon_url` de `GET /api/public/app-info/`), gérer les valeurs absentes,
respecter la taille de papier et afficher l'établissement actif. Ne pas
présumer qu'un document ou une pièce jointe est disponible en PDF si aucun
fichier ni endpoint de rendu n'est fourni.

## 11. Sécurité frontend

- Ne pas considérer les contrôles d'interface comme une frontière de sécurité.
- Limiter les données locales au minimum nécessaire au rôle et au contexte
  courant ; purger les données lorsque l'utilisateur change d'établissement
  ou perd son accès.
- Ne pas journaliser les corps financiers, mots de passe, clés ou jetons.
- Respecter les origines CORS et les règles CSP configurées côté serveur.
- Pour l'authentification de session, intégrer CSRF ; pour JWT Bearer, ne pas
  envoyer les jetons dans les URL.
- Ne jamais afficher de données d'une autre école lors d'un switch, d'un cache
  hit ou d'une erreur réseau.

## 12. Liste de vérification avant livraison

- [ ] URL de base par environnement et TLS en production.
- [ ] Types générés ou revus à partir du schéma OpenAPI courant.
- [ ] Connexion, renouvellement, déconnexion et expiration testés.
- [ ] Établissement actif changé, validé côté API et isolé dans le cache.
- [ ] Recherche caissier et paiement testés avec retry d'idempotence.
- [ ] Erreurs métier, conflits, pagination et réponses partielles affichés.
- [ ] Imports : aperçu, correction, confirmation et commit partiel testés.
- [ ] Synchronisation : perte réseau, retry du même lot et curseur testés.
- [ ] Données locales et jetons protégés conformément à la plateforme.
- [ ] PDF utilise les paramètres de l'école et les données provenant de l'API.
- [ ] Aucun endpoint ou action n'est rendu disponible sur la seule base d'un
  contrôle frontend.

## 13. Retours du test du 07/12/2026

Corrections backend livrées le 08/12/2026 (tâches B1 à B9 du rapport de test)
et champs à exploiter côté client :

- `POST /api/transactions/` (paiement d'élève) : `applied_amount`,
  `applied_currency` et `applied_rate` indiquent le montant imputé sur la dette
  (converti au taux du jour si l'élève paie dans une autre devise que celle de
  la dette). Sans taux défini pour la date, le paiement est refusé (400).
- Chaque opération porte `pending_reversal` (id de la demande d'extourne en
  attente, sinon `null`) : afficher « Annulation demandée » et masquer le
  bouton. Une 2e demande renvoie `409` avec la demande existante.
- `GET /api/audit/` : `user_name`, `school_name`, `action_display`,
  `entity_display`, `entity_repr`, `summary` (phrase lisible) et `changes`
  (`[{field, before, after}]`, valeurs en texte) ; ne plus afficher
  `before` / `after` bruts.
- `POST /api/subscriptions/` : `end_date` facultative (fin du premier cycle
  de facturation).
- `POST /api/school-years/` accepte `copy_fee_scales_from` (et
  `augmentation_pct`) : année et barèmes créés en une seule opération.
- Les e-mails partent après la réponse : une création de compte renvoie
  immédiatement `initial_password`. Après une erreur ou un délai dépassé,
  recharger les données avant de proposer un nouvel envoi (le serveur a pu
  enregistrer l'opération) et désactiver le bouton pendant l'envoi.
- Le Directeur, le Proviseur et les rôles sans permission financière
  reçoivent `403` sur les rubriques, barèmes, taux, catégories de dépenses et
  dettes : construire le menu à partir de `permissions` (`GET /api/me/`),
  par exemple « Frais scolaires » seulement avec `fees.view` et `debts.view`.
- Reçus : utiliser `paper_size` / `paper_width_mm` des règles de l'école
  (ticket 80 mm, A5…) plutôt qu'un format fixe.

