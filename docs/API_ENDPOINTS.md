# Catalogue exhaustif des URLs API

Catalogue généré depuis OpenAPI : **293 opérations sur 152 chemins**.

**Origine de production :** `https://api.codegrowthalive.com`  
**Préfixe API :** `/api`  
**Swagger UI :** <https://api.codegrowthalive.com/api/docs/>  
**Schéma OpenAPI :** <https://api.codegrowthalive.com/api/schema/>  
**ReDoc :** <https://api.codegrowthalive.com/api/redoc/>

Les accolades, par exemple `{id}`, désignent un paramètre de chemin à remplacer. Dans les corps et réponses, `*` marque un champ requis dans le sens indiqué ; les champs en lecture seule ou écriture seule sont filtrés selon la requête/réponse. Les schémas complets, énumérations et exemples sont publiés dans OpenAPI. Les endpoints de production exigent un compte réel autorisé ; les identifiants seed ne sont valides que dans une base locale/test.

Ce fichier est un instantané documentaire ; le schéma OpenAPI servi par l’environnement cible fait foi en cas de divergence.

## Abonnements

### `GET /api/subscriptions/`

- **URL de production :** <https://api.codegrowthalive.com/api/subscriptions/>
- **Résumé :** Lister — abonnements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `plan` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string), `status` (requête, facultatif, valeurs : `active`, `cancelled`, `suspended`, `trial`)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedSubscriptionList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — abonnements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/subscriptions/`

- **URL de production :** <https://api.codegrowthalive.com/api/subscriptions/>
- **Résumé :** Créer — abonnements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Subscription` — `school` *, `plan` *, `start_date` *, `end_date` *, `status`, `price`, `currency`, `billing_cycle`, `notes`, `extra_features`; `application/x-www-form-urlencoded` (obligatoire) : `Subscription` — `school` *, `plan` *, `start_date` *, `end_date` *, `status`, `price`, `currency`, `billing_cycle`, `notes`, `extra_features`; `multipart/form-data` (obligatoire) : `Subscription` — `school` *, `plan` *, `start_date` *, `end_date` *, `status`, `price`, `currency`, `billing_cycle`, `notes`, `extra_features`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Subscription` — `id` *, `school` *, `school_name` *, `plan` *, `plan_name` *, `start_date` *, `end_date` *, `status`, `status_display` *, `is_active` *, `price`, `currency`, `billing_cycle`, `notes`, `extra_features`, `created_at` *, `updated_at` *
- **Description :** Créer — abonnements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/subscriptions/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/subscriptions/{id}/>
- **Résumé :** Consulter — abonnements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Subscription` — `id` *, `school` *, `school_name` *, `plan` *, `plan_name` *, `start_date` *, `end_date` *, `status`, `status_display` *, `is_active` *, `price`, `currency`, `billing_cycle`, `notes`, `extra_features`, `created_at` *, `updated_at` *
- **Description :** Consulter — abonnements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/subscriptions/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/subscriptions/{id}/>
- **Résumé :** Remplacer — abonnements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Subscription` — `school` *, `plan` *, `start_date` *, `end_date` *, `status`, `price`, `currency`, `billing_cycle`, `notes`, `extra_features`; `application/x-www-form-urlencoded` (obligatoire) : `Subscription` — `school` *, `plan` *, `start_date` *, `end_date` *, `status`, `price`, `currency`, `billing_cycle`, `notes`, `extra_features`; `multipart/form-data` (obligatoire) : `Subscription` — `school` *, `plan` *, `start_date` *, `end_date` *, `status`, `price`, `currency`, `billing_cycle`, `notes`, `extra_features`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Subscription` — `id` *, `school` *, `school_name` *, `plan` *, `plan_name` *, `start_date` *, `end_date` *, `status`, `status_display` *, `is_active` *, `price`, `currency`, `billing_cycle`, `notes`, `extra_features`, `created_at` *, `updated_at` *
- **Description :** Remplacer — abonnements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/subscriptions/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/subscriptions/{id}/>
- **Résumé :** Mettre à jour — abonnements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedSubscription` — `school`, `plan`, `start_date`, `end_date`, `status`, `price`, `currency`, `billing_cycle`, `notes`, `extra_features`; `application/x-www-form-urlencoded` (facultatif) : `PatchedSubscription` — `school`, `plan`, `start_date`, `end_date`, `status`, `price`, `currency`, `billing_cycle`, `notes`, `extra_features`; `multipart/form-data` (facultatif) : `PatchedSubscription` — `school`, `plan`, `start_date`, `end_date`, `status`, `price`, `currency`, `billing_cycle`, `notes`, `extra_features`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Subscription` — `id` *, `school` *, `school_name` *, `plan` *, `plan_name` *, `start_date` *, `end_date` *, `status`, `status_display` *, `is_active` *, `price`, `currency`, `billing_cycle`, `notes`, `extra_features`, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — abonnements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/subscriptions/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/subscriptions/{id}/>
- **Résumé :** Supprimer — abonnements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — abonnements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/subscriptions/{id}/renew/`

- **URL de production :** <https://api.codegrowthalive.com/api/subscriptions/{id}/renew/>
- **Résumé :** Créer — Abonnements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `SubscriptionRenewRequest` — `periods`; `application/x-www-form-urlencoded` (facultatif) : `SubscriptionRenewRequest` — `periods`; `multipart/form-data` (facultatif) : `SubscriptionRenewRequest` — `periods`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Subscription` — `id` *, `school` *, `school_name` *, `plan` *, `plan_name` *, `start_date` *, `end_date` *, `status`, `status_display` *, `is_active` *, `price`, `currency`, `billing_cycle`, `notes`, `extra_features`, `created_at` *, `updated_at` *
- **Description :** Créer — Abonnements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Administration de la plateforme

### `GET /api/platform/overview/`

- **URL de production :** <https://api.codegrowthalive.com/api/platform/overview/>
- **Résumé :** Consulter la synthèse de la plateforme
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Renvoie les principaux décomptes de la plateforme. Réservé à l'administrateur de plateforme.

### `GET /api/platform/owners/`

- **URL de production :** <https://api.codegrowthalive.com/api/platform/owners/>
- **Résumé :** Lister les établissements et leurs responsables
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : Liste de `SchoolOwner` — `school` *, `school_name` *, `school_is_active` *, `owner` *, `owner_username` *, `owner_name` *, `owner_email` *, `owner_phone` *, `owner_is_active` *, `owner_role` *, `membership_is_primary` *, `owned_schools_count` *
- **Description :** Recherche les établissements et leurs responsables selon les filtres disponibles. Réservé à l'administrateur de plateforme.

### `POST /api/platform/plans/`

- **URL de production :** <https://api.codegrowthalive.com/api/platform/plans/>
- **Résumé :** Créer un forfait
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Plan` — `code` *, `name` *, `description`, `price`, `currency`, `billing_cycle`, `max_students`, `max_users`, `is_active`, `sort_order`, `features`; `application/x-www-form-urlencoded` (obligatoire) : `Plan` — `code` *, `name` *, `description`, `price`, `currency`, `billing_cycle`, `max_students`, `max_users`, `is_active`, `sort_order`, `features`; `multipart/form-data` (obligatoire) : `Plan` — `code` *, `name` *, `description`, `price`, `currency`, `billing_cycle`, `max_students`, `max_users`, `is_active`, `sort_order`, `features`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Plan` — `id` *, `code` *, `name` *, `description`, `price`, `currency`, `billing_cycle`, `billing_cycle_display` *, `max_students`, `max_users`, `is_active`, `sort_order`, `features`, `subscriptions_count` *
- **Description :** Crée un forfait commercial. Réservé à l'administrateur de plateforme.

### `POST /api/platform/schools/{id}/activate/`

- **URL de production :** <https://api.codegrowthalive.com/api/platform/schools/{id}/activate/>
- **Résumé :** Activer un établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : object; `application/x-www-form-urlencoded` (facultatif) : object; `multipart/form-data` (facultatif) : object
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `School` — `id` *, `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `owner_name` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Activer un établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/platform/schools/{id}/deactivate/`

- **URL de production :** <https://api.codegrowthalive.com/api/platform/schools/{id}/deactivate/>
- **Résumé :** Désactiver un établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : object; `application/x-www-form-urlencoded` (facultatif) : object; `multipart/form-data` (facultatif) : object
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `School` — `id` *, `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `owner_name` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Désactiver un établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/platform/schools/{id}/owner/`

- **URL de production :** <https://api.codegrowthalive.com/api/platform/schools/{id}/owner/>
- **Résumé :** Gérer le responsable d'un établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedSchoolOwnerUpdate` — `owner`; `application/x-www-form-urlencoded` (facultatif) : `PatchedSchoolOwnerUpdate` — `owner`; `multipart/form-data` (facultatif) : `PatchedSchoolOwnerUpdate` — `owner`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `School` — `id` *, `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `owner_name` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Gérer le responsable d'un établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/platform/schools/{id}/owner/`

- **URL de production :** <https://api.codegrowthalive.com/api/platform/schools/{id}/owner/>
- **Résumé :** Gérer le responsable d'un établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Gérer le responsable d'un établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/platform/schools/{id}/promoter/`

- **URL de production :** <https://api.codegrowthalive.com/api/platform/schools/{id}/promoter/>
- **Résumé :** Créer un promoteur pour un établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `PlatformPromoterCreateRequest` — `username` *, `email`, `first_name`, `last_name`, `password`; `application/x-www-form-urlencoded` (obligatoire) : `PlatformPromoterCreateRequest` — `username` *, `email`, `first_name`, `last_name`, `password`; `multipart/form-data` (obligatoire) : `PlatformPromoterCreateRequest` — `username` *, `email`, `first_name`, `last_name`, `password`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PlatformPromoterCreateResponse` — `user` *, `initial_password` *
- **Description :** Créer un promoteur pour un établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/platform/users/`

- **URL de production :** <https://api.codegrowthalive.com/api/platform/users/>
- **Résumé :** Lister les utilisateurs de la plateforme
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : Liste de `User` — `id` *, `username` *, `email` *, `first_name`, `last_name`, `role`, `role_display` *, `phone`, `sexe`, `address`, `is_active`, `must_change_password` *, `last_login` *, `date_joined` *, `schools` *
- **Description :** Renvoie au plus 100 utilisateurs, éventuellement filtrés par établissement. Réservé à l'administrateur de plateforme.

## Affectations financières

### `GET /api/allocations/`

- **URL de production :** <https://api.codegrowthalive.com/api/allocations/>
- **Résumé :** Lister — affectations financières
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `bucket` (requête, facultatif, valeurs : `OPERATIONS`, `PERSONNEL`), `currency` (requête, facultatif, valeurs : `CDF`, `USD`), `is_reversal` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string), `source` (requête, facultatif, integer), `status` (requête, facultatif, valeurs : `POSTED`, `REVERSED`)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedAllocationList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — affectations financières. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/allocations/`

- **URL de production :** <https://api.codegrowthalive.com/api/allocations/>
- **Résumé :** Créer — affectations financières
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (facultatif) : `Allocation`; `application/x-www-form-urlencoded` (facultatif) : `Allocation`; `multipart/form-data` (facultatif) : `Allocation`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Allocation` — `id` *, `school` *, `source` *, `rule` *, `line` *, `bucket` *, `amount` *, `currency` *, `cash_box` *, `status` *, `is_reversal` *, `reversal_of` *, `reason` *, `signed_amount` *, `created_at` *, `updated_at` *
- **Description :** Créer — affectations financières. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/allocations/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/allocations/{id}/>
- **Résumé :** Consulter — affectations financières
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Allocation` — `id` *, `school` *, `source` *, `rule` *, `line` *, `bucket` *, `amount` *, `currency` *, `cash_box` *, `status` *, `is_reversal` *, `reversal_of` *, `reason` *, `signed_amount` *, `created_at` *, `updated_at` *
- **Description :** Consulter — affectations financières. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/allocations/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/allocations/{id}/>
- **Résumé :** Remplacer — affectations financières
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `Allocation`; `application/x-www-form-urlencoded` (facultatif) : `Allocation`; `multipart/form-data` (facultatif) : `Allocation`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Allocation` — `id` *, `school` *, `source` *, `rule` *, `line` *, `bucket` *, `amount` *, `currency` *, `cash_box` *, `status` *, `is_reversal` *, `reversal_of` *, `reason` *, `signed_amount` *, `created_at` *, `updated_at` *
- **Description :** Remplacer — affectations financières. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Affectations pédagogiques

### `GET /api/assignments/`

- **URL de production :** <https://api.codegrowthalive.com/api/assignments/>
- **Résumé :** Lister — affectations pédagogiques
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school_class` (requête, facultatif, integer), `school_year` (requête, facultatif, integer), `search` (requête, facultatif, string), `staff` (requête, facultatif, integer), `subject` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedAssignmentList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — affectations pédagogiques. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/assignments/`

- **URL de production :** <https://api.codegrowthalive.com/api/assignments/>
- **Résumé :** Créer — affectations pédagogiques
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Assignment` — `staff` *, `school_class` *, `subject`, `school_year` *; `application/x-www-form-urlencoded` (obligatoire) : `Assignment` — `staff` *, `school_class` *, `subject`, `school_year` *; `multipart/form-data` (obligatoire) : `Assignment` — `staff` *, `school_class` *, `subject`, `school_year` *
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Assignment` — `id` *, `staff` *, `school_class` *, `subject`, `school_year` *, `created_at` *, `updated_at` *
- **Description :** Créer — affectations pédagogiques. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/assignments/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/assignments/{id}/>
- **Résumé :** Consulter — affectations pédagogiques
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Assignment` — `id` *, `staff` *, `school_class` *, `subject`, `school_year` *, `created_at` *, `updated_at` *
- **Description :** Consulter — affectations pédagogiques. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/assignments/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/assignments/{id}/>
- **Résumé :** Remplacer — affectations pédagogiques
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Assignment` — `staff` *, `school_class` *, `subject`, `school_year` *; `application/x-www-form-urlencoded` (obligatoire) : `Assignment` — `staff` *, `school_class` *, `subject`, `school_year` *; `multipart/form-data` (obligatoire) : `Assignment` — `staff` *, `school_class` *, `subject`, `school_year` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Assignment` — `id` *, `staff` *, `school_class` *, `subject`, `school_year` *, `created_at` *, `updated_at` *
- **Description :** Remplacer — affectations pédagogiques. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/assignments/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/assignments/{id}/>
- **Résumé :** Mettre à jour — affectations pédagogiques
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedAssignment` — `staff`, `school_class`, `subject`, `school_year`; `application/x-www-form-urlencoded` (facultatif) : `PatchedAssignment` — `staff`, `school_class`, `subject`, `school_year`; `multipart/form-data` (facultatif) : `PatchedAssignment` — `staff`, `school_class`, `subject`, `school_year`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Assignment` — `id` *, `staff` *, `school_class` *, `subject`, `school_year` *, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — affectations pédagogiques. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/assignments/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/assignments/{id}/>
- **Résumé :** Supprimer — affectations pédagogiques
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — affectations pédagogiques. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Années scolaires

### `GET /api/school-years/`

- **URL de production :** <https://api.codegrowthalive.com/api/school-years/>
- **Résumé :** Lister — années scolaires
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `is_active` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedSchoolYearList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — années scolaires. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/school-years/`

- **URL de production :** <https://api.codegrowthalive.com/api/school-years/>
- **Résumé :** Créer — années scolaires
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`; `multipart/form-data` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `SchoolYear` — `id` *, `school` *, `name`, `start_date` *, `end_date` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Créer — années scolaires. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/school-years/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/school-years/{id}/>
- **Résumé :** Consulter — années scolaires
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SchoolYear` — `id` *, `school` *, `name`, `start_date` *, `end_date` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Consulter — années scolaires. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/school-years/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/school-years/{id}/>
- **Résumé :** Remplacer — années scolaires
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`; `multipart/form-data` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SchoolYear` — `id` *, `school` *, `name`, `start_date` *, `end_date` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Remplacer — années scolaires. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/school-years/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/school-years/{id}/>
- **Résumé :** Mettre à jour — années scolaires
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedSchoolYear` — `school`, `name`, `start_date`, `end_date`, `is_active`; `application/x-www-form-urlencoded` (facultatif) : `PatchedSchoolYear` — `school`, `name`, `start_date`, `end_date`, `is_active`; `multipart/form-data` (facultatif) : `PatchedSchoolYear` — `school`, `name`, `start_date`, `end_date`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SchoolYear` — `id` *, `school` *, `name`, `start_date` *, `end_date` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — années scolaires. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/school-years/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/school-years/{id}/>
- **Résumé :** Supprimer — années scolaires
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — années scolaires. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/school-years/{id}/activate/`

- **URL de production :** <https://api.codegrowthalive.com/api/school-years/{id}/activate/>
- **Résumé :** Activer une année scolaire
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`; `multipart/form-data` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SchoolYear` — `id` *, `school` *, `name`, `start_date` *, `end_date` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Active l'année scolaire ciblée et désactive l'année précédemment active pour cet établissement.

### `POST /api/school-years/{id}/copy-fee-scales/`

- **URL de production :** <https://api.codegrowthalive.com/api/school-years/{id}/copy-fee-scales/>
- **Résumé :** Copier les barèmes de frais
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`; `multipart/form-data` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SchoolYear` — `id` *, `school` *, `name`, `start_date` *, `end_date` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Copie les barèmes d'une année scolaire source vers l'année ciblée, avec une éventuelle augmentation.

### `POST /api/school-years/{id}/generate-debts/`

- **URL de production :** <https://api.codegrowthalive.com/api/school-years/{id}/generate-debts/>
- **Résumé :** Générer les dettes scolaires
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`; `multipart/form-data` (obligatoire) : `SchoolYear` — `school` *, `name`, `start_date` *, `end_date` *, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SchoolYear` — `id` *, `school` *, `name`, `start_date` *, `end_date` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Génère les dettes à partir des barèmes applicables à l'année scolaire ciblée.

### `GET /api/school-years/{id}/summary/`

- **URL de production :** <https://api.codegrowthalive.com/api/school-years/{id}/summary/>
- **Résumé :** Consulter le bilan d'une année scolaire
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Renvoie les effectifs, dettes et encaissements de l'année scolaire ciblée.

## Authentification

### `POST /api/auth/change-password/`

- **URL de production :** <https://api.codegrowthalive.com/api/auth/change-password/>
- **Résumé :** Changer le mot de passe
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `ChangePassword` — `old_password` *, `new_password` *, `new_password_confirm` *; `application/x-www-form-urlencoded` (obligatoire) : `ChangePassword` — `old_password` *, `new_password` *, `new_password_confirm` *; `multipart/form-data` (obligatoire) : `ChangePassword` — `old_password` *, `new_password` *, `new_password_confirm` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ChangePassword`
- **Description :** Modifie le mot de passe du compte authentifié après vérification de l'ancien mot de passe.

### `POST /api/auth/forgot-password/`

- **URL de production :** <https://api.codegrowthalive.com/api/auth/forgot-password/>
- **Résumé :** Demander une réinitialisation du mot de passe
- **Accès :** Authentification facultative ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (facultatif) : `ForgotPassword` — `email`, `username`; `application/x-www-form-urlencoded` (facultatif) : `ForgotPassword` — `email`, `username`; `multipart/form-data` (facultatif) : `ForgotPassword` — `email`, `username`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ForgotPassword` — `email`, `username`
- **Description :** Demande l'envoi d'un lien de réinitialisation sans révéler si l'adresse correspond à un compte.

### `POST /api/auth/login/`

- **URL de production :** <https://api.codegrowthalive.com/api/auth/login/>
- **Résumé :** Se connecter
- **Accès :** Authentification facultative ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Login` — `username`, `email`, `password` *; `application/x-www-form-urlencoded` (obligatoire) : `Login` — `username`, `email`, `password` *; `multipart/form-data` (obligatoire) : `Login` — `username`, `email`, `password` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Login` — `username`, `email`
- **Description :** Authentifie un compte avec son adresse e-mail ou son nom d'utilisateur et renvoie les jetons JWT ainsi que le profil.

### `POST /api/auth/logout/`

- **URL de production :** <https://api.codegrowthalive.com/api/auth/logout/>
- **Résumé :** Se déconnecter
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (facultatif) : `Logout` — `refresh`; `application/x-www-form-urlencoded` (facultatif) : `Logout` — `refresh`; `multipart/form-data` (facultatif) : `Logout` — `refresh`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Logout` — `refresh`
- **Description :** Révoque le jeton de renouvellement fourni en l'ajoutant à la liste de révocation.

### `POST /api/auth/refresh/`

- **URL de production :** <https://api.codegrowthalive.com/api/auth/refresh/>
- **Résumé :** Renouveler un jeton
- **Accès :** Voir les règles d’accès dans Swagger.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `TokenRefresh` — `refresh` *; `application/x-www-form-urlencoded` (obligatoire) : `TokenRefresh` — `refresh` *; `multipart/form-data` (obligatoire) : `TokenRefresh` — `refresh` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `TokenRefresh` — `access` *, `refresh` *
- **Description :** Échange un jeton de renouvellement valide contre un nouveau jeton d'accès.

### `POST /api/auth/register/`

- **URL de production :** <https://api.codegrowthalive.com/api/auth/register/>
- **Résumé :** Créer un compte
- **Accès :** Authentification facultative ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Register` — `username` *, `email` *, `first_name`, `last_name`, `phone`, `sexe`, `password` *, `password_confirm` *; `application/x-www-form-urlencoded` (obligatoire) : `Register` — `username` *, `email` *, `first_name`, `last_name`, `phone`, `sexe`, `password` *, `password_confirm` *; `multipart/form-data` (obligatoire) : `Register` — `username` *, `email` *, `first_name`, `last_name`, `phone`, `sexe`, `password` *, `password_confirm` *
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Register` — `id` *, `username` *, `email` *, `first_name`, `last_name`, `phone`, `sexe`
- **Description :** Crée un compte utilisateur. Son activation dépend de la configuration du serveur.

### `POST /api/auth/reset-password/`

- **URL de production :** <https://api.codegrowthalive.com/api/auth/reset-password/>
- **Résumé :** Réinitialiser le mot de passe
- **Accès :** Authentification facultative ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `ResetPassword` — `uid` *, `token` *, `new_password` *, `new_password_confirm` *; `application/x-www-form-urlencoded` (obligatoire) : `ResetPassword` — `uid` *, `token` *, `new_password` *, `new_password_confirm` *; `multipart/form-data` (obligatoire) : `ResetPassword` — `uid` *, `token` *, `new_password` *, `new_password_confirm` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ResetPassword` — `uid` *, `token` *
- **Description :** Définit un nouveau mot de passe à partir de l'identifiant et du jeton de réinitialisation.

### `POST /api/auth/signup/`

- **URL de production :** <https://api.codegrowthalive.com/api/auth/signup/>
- **Résumé :** Créer un compte (alias)
- **Accès :** Authentification facultative ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Register` — `username` *, `email` *, `first_name`, `last_name`, `phone`, `sexe`, `password` *, `password_confirm` *; `application/x-www-form-urlencoded` (obligatoire) : `Register` — `username` *, `email` *, `first_name`, `last_name`, `phone`, `sexe`, `password` *, `password_confirm` *; `multipart/form-data` (obligatoire) : `Register` — `username` *, `email` *, `first_name`, `last_name`, `phone`, `sexe`, `password` *, `password_confirm` *
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Register` — `id` *, `username` *, `email` *, `first_name`, `last_name`, `phone`, `sexe`
- **Description :** Alias de la route d'inscription `/api/auth/register/`.

### `POST /api/auth/verify/`

- **URL de production :** <https://api.codegrowthalive.com/api/auth/verify/>
- **Résumé :** Vérifier un jeton
- **Accès :** Voir les règles d’accès dans Swagger.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `TokenVerify` — `token` *; `application/x-www-form-urlencoded` (obligatoire) : `TokenVerify` — `token` *; `multipart/form-data` (obligatoire) : `TokenVerify` — `token` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `TokenVerify`
- **Description :** Vérifie la validité du jeton JWT fourni.

## Avances sur salaire

### `GET /api/salary-advances/`

- **URL de production :** <https://api.codegrowthalive.com/api/salary-advances/>
- **Résumé :** Lister — avances sur salaire
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `currency` (requête, facultatif, valeurs : `CDF`, `USD`), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `recovery_plan` (requête, facultatif, valeurs : `FULL_NEXT_PAYSLIP`, `INSTALLMENTS`), `search` (requête, facultatif, string), `staff` (requête, facultatif, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedSalaryAdvanceList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — avances sur salaire. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/salary-advances/`

- **URL de production :** <https://api.codegrowthalive.com/api/salary-advances/>
- **Résumé :** Créer — avances sur salaire
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `SalaryAdvance` — `school` *, `staff` *, `amount` *, `currency` *, `date` *, `transaction` *, `recovery_plan`; `application/x-www-form-urlencoded` (obligatoire) : `SalaryAdvance` — `school` *, `staff` *, `amount` *, `currency` *, `date` *, `transaction` *, `recovery_plan`; `multipart/form-data` (obligatoire) : `SalaryAdvance` — `school` *, `staff` *, `amount` *, `currency` *, `date` *, `transaction` *, `recovery_plan`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `SalaryAdvance` — `id` *, `school` *, `staff` *, `amount` *, `currency` *, `date` *, `transaction` *, `recovery_plan`, `remaining` *, `created_at` *, `updated_at` *
- **Description :** Créer — avances sur salaire. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/salary-advances/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/salary-advances/{id}/>
- **Résumé :** Consulter — avances sur salaire
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SalaryAdvance` — `id` *, `school` *, `staff` *, `amount` *, `currency` *, `date` *, `transaction` *, `recovery_plan`, `remaining` *, `created_at` *, `updated_at` *
- **Description :** Consulter — avances sur salaire. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/salary-advances/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/salary-advances/{id}/>
- **Résumé :** Remplacer — avances sur salaire
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `SalaryAdvance` — `school` *, `staff` *, `amount` *, `currency` *, `date` *, `transaction` *, `recovery_plan`; `application/x-www-form-urlencoded` (obligatoire) : `SalaryAdvance` — `school` *, `staff` *, `amount` *, `currency` *, `date` *, `transaction` *, `recovery_plan`; `multipart/form-data` (obligatoire) : `SalaryAdvance` — `school` *, `staff` *, `amount` *, `currency` *, `date` *, `transaction` *, `recovery_plan`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SalaryAdvance` — `id` *, `school` *, `staff` *, `amount` *, `currency` *, `date` *, `transaction` *, `recovery_plan`, `remaining` *, `created_at` *, `updated_at` *
- **Description :** Remplacer — avances sur salaire. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/salary-advances/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/salary-advances/{id}/>
- **Résumé :** Mettre à jour — avances sur salaire
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedSalaryAdvance` — `school`, `staff`, `amount`, `currency`, `date`, `transaction`, `recovery_plan`; `application/x-www-form-urlencoded` (facultatif) : `PatchedSalaryAdvance` — `school`, `staff`, `amount`, `currency`, `date`, `transaction`, `recovery_plan`; `multipart/form-data` (facultatif) : `PatchedSalaryAdvance` — `school`, `staff`, `amount`, `currency`, `date`, `transaction`, `recovery_plan`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SalaryAdvance` — `id` *, `school` *, `staff` *, `amount` *, `currency` *, `date` *, `transaction` *, `recovery_plan`, `remaining` *, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — avances sur salaire. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/salary-advances/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/salary-advances/{id}/>
- **Résumé :** Supprimer — avances sur salaire
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — avances sur salaire. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Barèmes de frais

### `GET /api/fee-scales/`

- **URL de production :** <https://api.codegrowthalive.com/api/fee-scales/>
- **Résumé :** Lister — barèmes de frais
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `currency` (requête, facultatif, valeurs : `CDF`, `USD`), `fee_item` (requête, facultatif, integer), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school_class` (requête, facultatif, integer), `school_year` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedFeeScaleList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — barèmes de frais. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/fee-scales/`

- **URL de production :** <https://api.codegrowthalive.com/api/fee-scales/>
- **Résumé :** Créer — barèmes de frais
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `FeeScale` — `fee_item` *, `school_class` *, `school_year` *, `amount` *, `currency` *; `application/x-www-form-urlencoded` (obligatoire) : `FeeScale` — `fee_item` *, `school_class` *, `school_year` *, `amount` *, `currency` *; `multipart/form-data` (obligatoire) : `FeeScale` — `fee_item` *, `school_class` *, `school_year` *, `amount` *, `currency` *
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `FeeScale` — `id` *, `fee_item` *, `fee_item_label` *, `school_class` *, `class_name` *, `school_year` *, `amount` *, `currency` *, `installments` *
- **Description :** Créer — barèmes de frais. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/fee-scales/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/fee-scales/{id}/>
- **Résumé :** Consulter — barèmes de frais
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `FeeScale` — `id` *, `fee_item` *, `fee_item_label` *, `school_class` *, `class_name` *, `school_year` *, `amount` *, `currency` *, `installments` *
- **Description :** Consulter — barèmes de frais. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/fee-scales/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/fee-scales/{id}/>
- **Résumé :** Remplacer — barèmes de frais
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `FeeScale` — `fee_item` *, `school_class` *, `school_year` *, `amount` *, `currency` *; `application/x-www-form-urlencoded` (obligatoire) : `FeeScale` — `fee_item` *, `school_class` *, `school_year` *, `amount` *, `currency` *; `multipart/form-data` (obligatoire) : `FeeScale` — `fee_item` *, `school_class` *, `school_year` *, `amount` *, `currency` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `FeeScale` — `id` *, `fee_item` *, `fee_item_label` *, `school_class` *, `class_name` *, `school_year` *, `amount` *, `currency` *, `installments` *
- **Description :** Remplacer — barèmes de frais. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/fee-scales/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/fee-scales/{id}/>
- **Résumé :** Mettre à jour — barèmes de frais
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedFeeScale` — `fee_item`, `school_class`, `school_year`, `amount`, `currency`; `application/x-www-form-urlencoded` (facultatif) : `PatchedFeeScale` — `fee_item`, `school_class`, `school_year`, `amount`, `currency`; `multipart/form-data` (facultatif) : `PatchedFeeScale` — `fee_item`, `school_class`, `school_year`, `amount`, `currency`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `FeeScale` — `id` *, `fee_item` *, `fee_item_label` *, `school_class` *, `class_name` *, `school_year` *, `amount` *, `currency` *, `installments` *
- **Description :** Mettre à jour — barèmes de frais. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/fee-scales/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/fee-scales/{id}/>
- **Résumé :** Supprimer — barèmes de frais
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — barèmes de frais. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Caisses

### `GET /api/cash-boxes/`

- **URL de production :** <https://api.codegrowthalive.com/api/cash-boxes/>
- **Résumé :** Lister — caisses
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `direction` (requête, facultatif, integer), `is_active` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedCashBoxList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — caisses. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/cash-boxes/`

- **URL de production :** <https://api.codegrowthalive.com/api/cash-boxes/>
- **Résumé :** Créer — caisses
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `CashBox` — `school` *, `code` *, `label` *, `direction` *, `cashier`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `CashBox` — `school` *, `code` *, `label` *, `direction` *, `cashier`, `is_active`; `multipart/form-data` (obligatoire) : `CashBox` — `school` *, `code` *, `label` *, `direction` *, `cashier`, `is_active`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `CashBox` — `id` *, `school` *, `code` *, `label` *, `direction` *, `cashier`, `is_active`, `balance_usd` *, `balance_cdf` *, `created_at` *, `updated_at` *
- **Description :** Créer — caisses. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/cash-boxes/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/cash-boxes/{id}/>
- **Résumé :** Consulter — caisses
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `CashBox` — `id` *, `school` *, `code` *, `label` *, `direction` *, `cashier`, `is_active`, `balance_usd` *, `balance_cdf` *, `created_at` *, `updated_at` *
- **Description :** Consulter — caisses. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/cash-boxes/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/cash-boxes/{id}/>
- **Résumé :** Remplacer — caisses
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `CashBox` — `school` *, `code` *, `label` *, `direction` *, `cashier`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `CashBox` — `school` *, `code` *, `label` *, `direction` *, `cashier`, `is_active`; `multipart/form-data` (obligatoire) : `CashBox` — `school` *, `code` *, `label` *, `direction` *, `cashier`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `CashBox` — `id` *, `school` *, `code` *, `label` *, `direction` *, `cashier`, `is_active`, `balance_usd` *, `balance_cdf` *, `created_at` *, `updated_at` *
- **Description :** Remplacer — caisses. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/cash-boxes/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/cash-boxes/{id}/>
- **Résumé :** Mettre à jour — caisses
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedCashBox` — `school`, `code`, `label`, `direction`, `cashier`, `is_active`; `application/x-www-form-urlencoded` (facultatif) : `PatchedCashBox` — `school`, `code`, `label`, `direction`, `cashier`, `is_active`; `multipart/form-data` (facultatif) : `PatchedCashBox` — `school`, `code`, `label`, `direction`, `cashier`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `CashBox` — `id` *, `school` *, `code` *, `label` *, `direction` *, `cashier`, `is_active`, `balance_usd` *, `balance_cdf` *, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — caisses. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/cash-boxes/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/cash-boxes/{id}/>
- **Résumé :** Supprimer — caisses
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — caisses. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/cash-boxes/{id}/journal/`

- **URL de production :** <https://api.codegrowthalive.com/api/cash-boxes/{id}/journal/>
- **Résumé :** Consulter le journal d'une caisse
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `CashBox` — `id` *, `school` *, `code` *, `label` *, `direction` *, `cashier`, `is_active`, `balance_usd` *, `balance_cdf` *, `created_at` *, `updated_at` *
- **Description :** Renvoie les opérations de caisse accessibles pour l'établissement et les filtres fournis.

## Catalogue des permissions

### `GET /api/permissions/`

- **URL de production :** <https://api.codegrowthalive.com/api/permissions/>
- **Résumé :** Consulter le catalogue des permissions
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Renvoie les permissions disponibles, regroupées par domaine, pour configurer les types d'utilisateurs.

## Catégories de dépenses

### `GET /api/expense-categories/`

- **URL de production :** <https://api.codegrowthalive.com/api/expense-categories/>
- **Résumé :** Lister — catégories de dépenses
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `direction` (requête, facultatif, integer), `is_active` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedExpenseCategoryList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — catégories de dépenses. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/expense-categories/`

- **URL de production :** <https://api.codegrowthalive.com/api/expense-categories/>
- **Résumé :** Créer — catégories de dépenses
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `ExpenseCategory` — `school` *, `label` *, `direction`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `ExpenseCategory` — `school` *, `label` *, `direction`, `is_active`; `multipart/form-data` (obligatoire) : `ExpenseCategory` — `school` *, `label` *, `direction`, `is_active`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `ExpenseCategory` — `id` *, `school` *, `label` *, `direction`, `is_active`, `created_at` *, `updated_at` *
- **Description :** Créer — catégories de dépenses. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/expense-categories/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/expense-categories/{id}/>
- **Résumé :** Consulter — catégories de dépenses
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ExpenseCategory` — `id` *, `school` *, `label` *, `direction`, `is_active`, `created_at` *, `updated_at` *
- **Description :** Consulter — catégories de dépenses. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/expense-categories/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/expense-categories/{id}/>
- **Résumé :** Remplacer — catégories de dépenses
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `ExpenseCategory` — `school` *, `label` *, `direction`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `ExpenseCategory` — `school` *, `label` *, `direction`, `is_active`; `multipart/form-data` (obligatoire) : `ExpenseCategory` — `school` *, `label` *, `direction`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ExpenseCategory` — `id` *, `school` *, `label` *, `direction`, `is_active`, `created_at` *, `updated_at` *
- **Description :** Remplacer — catégories de dépenses. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/expense-categories/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/expense-categories/{id}/>
- **Résumé :** Mettre à jour — catégories de dépenses
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedExpenseCategory` — `school`, `label`, `direction`, `is_active`; `application/x-www-form-urlencoded` (facultatif) : `PatchedExpenseCategory` — `school`, `label`, `direction`, `is_active`; `multipart/form-data` (facultatif) : `PatchedExpenseCategory` — `school`, `label`, `direction`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ExpenseCategory` — `id` *, `school` *, `label` *, `direction`, `is_active`, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — catégories de dépenses. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/expense-categories/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/expense-categories/{id}/>
- **Résumé :** Supprimer — catégories de dépenses
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — catégories de dépenses. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Classes

### `GET /api/classes/`

- **URL de production :** <https://api.codegrowthalive.com/api/classes/>
- **Résumé :** Lister — classes
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `direction` (requête, facultatif, integer), `level` (requête, facultatif, string), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedClassList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — classes. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/classes/`

- **URL de production :** <https://api.codegrowthalive.com/api/classes/>
- **Résumé :** Créer — classes
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Class` — `direction` *, `name` *, `level`, `option`; `application/x-www-form-urlencoded` (obligatoire) : `Class` — `direction` *, `name` *, `level`, `option`; `multipart/form-data` (obligatoire) : `Class` — `direction` *, `name` *, `level`, `option`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Class` — `id` *, `direction` *, `direction_name` *, `name` *, `level`, `option`, `display_name` *, `created_at` *, `updated_at` *
- **Description :** Créer — classes. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/classes/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/classes/{id}/>
- **Résumé :** Consulter — classes
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Class` — `id` *, `direction` *, `direction_name` *, `name` *, `level`, `option`, `display_name` *, `created_at` *, `updated_at` *
- **Description :** Consulter — classes. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/classes/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/classes/{id}/>
- **Résumé :** Remplacer — classes
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Class` — `direction` *, `name` *, `level`, `option`; `application/x-www-form-urlencoded` (obligatoire) : `Class` — `direction` *, `name` *, `level`, `option`; `multipart/form-data` (obligatoire) : `Class` — `direction` *, `name` *, `level`, `option`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Class` — `id` *, `direction` *, `direction_name` *, `name` *, `level`, `option`, `display_name` *, `created_at` *, `updated_at` *
- **Description :** Remplacer — classes. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/classes/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/classes/{id}/>
- **Résumé :** Mettre à jour — classes
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedClass` — `direction`, `name`, `level`, `option`; `application/x-www-form-urlencoded` (facultatif) : `PatchedClass` — `direction`, `name`, `level`, `option`; `multipart/form-data` (facultatif) : `PatchedClass` — `direction`, `name`, `level`, `option`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Class` — `id` *, `direction` *, `direction_name` *, `name` *, `level`, `option`, `display_name` *, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — classes. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/classes/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/classes/{id}/>
- **Résumé :** Supprimer — classes
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — classes. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Clôtures de caisse

### `GET /api/cash-closures/`

- **URL de production :** <https://api.codegrowthalive.com/api/cash-closures/>
- **Résumé :** Lister — clôtures de caisse
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `cash_box` (requête, facultatif, integer), `currency` (requête, facultatif, valeurs : `CDF`, `USD`), `date` (requête, facultatif, date), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedCashClosureList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — clôtures de caisse. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/cash-closures/`

- **URL de production :** <https://api.codegrowthalive.com/api/cash-closures/>
- **Résumé :** Créer — clôtures de caisse
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `CashClosure` — `school` *, `cash_box` *, `date` *, `currency` *, `theoretical_balance` *, `counted_balance` *, `gap`; `application/x-www-form-urlencoded` (obligatoire) : `CashClosure` — `school` *, `cash_box` *, `date` *, `currency` *, `theoretical_balance` *, `counted_balance` *, `gap`; `multipart/form-data` (obligatoire) : `CashClosure` — `school` *, `cash_box` *, `date` *, `currency` *, `theoretical_balance` *, `counted_balance` *, `gap`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `CashClosure` — `id` *, `school` *, `cash_box` *, `date` *, `currency` *, `theoretical_balance` *, `counted_balance` *, `gap`, `created_at` *, `updated_at` *
- **Description :** Créer — clôtures de caisse. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/cash-closures/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/cash-closures/{id}/>
- **Résumé :** Consulter — clôtures de caisse
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `CashClosure` — `id` *, `school` *, `cash_box` *, `date` *, `currency` *, `theoretical_balance` *, `counted_balance` *, `gap`, `created_at` *, `updated_at` *
- **Description :** Consulter — clôtures de caisse. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/cash-closures/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/cash-closures/{id}/>
- **Résumé :** Remplacer — clôtures de caisse
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `CashClosure` — `school` *, `cash_box` *, `date` *, `currency` *, `theoretical_balance` *, `counted_balance` *, `gap`; `application/x-www-form-urlencoded` (obligatoire) : `CashClosure` — `school` *, `cash_box` *, `date` *, `currency` *, `theoretical_balance` *, `counted_balance` *, `gap`; `multipart/form-data` (obligatoire) : `CashClosure` — `school` *, `cash_box` *, `date` *, `currency` *, `theoretical_balance` *, `counted_balance` *, `gap`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `CashClosure` — `id` *, `school` *, `cash_box` *, `date` *, `currency` *, `theoretical_balance` *, `counted_balance` *, `gap`, `created_at` *, `updated_at` *
- **Description :** Remplacer — clôtures de caisse. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/cash-closures/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/cash-closures/{id}/>
- **Résumé :** Mettre à jour — clôtures de caisse
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedCashClosure` — `school`, `cash_box`, `date`, `currency`, `theoretical_balance`, `counted_balance`, `gap`; `application/x-www-form-urlencoded` (facultatif) : `PatchedCashClosure` — `school`, `cash_box`, `date`, `currency`, `theoretical_balance`, `counted_balance`, `gap`; `multipart/form-data` (facultatif) : `PatchedCashClosure` — `school`, `cash_box`, `date`, `currency`, `theoretical_balance`, `counted_balance`, `gap`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `CashClosure` — `id` *, `school` *, `cash_box` *, `date` *, `currency` *, `theoretical_balance` *, `counted_balance` *, `gap`, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — clôtures de caisse. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/cash-closures/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/cash-closures/{id}/>
- **Résumé :** Supprimer — clôtures de caisse
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — clôtures de caisse. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Contrats de salaire

### `GET /api/salary-contracts/`

- **URL de production :** <https://api.codegrowthalive.com/api/salary-contracts/>
- **Résumé :** Lister — contrats de salaire
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `currency` (requête, facultatif, valeurs : `CDF`, `USD`), `is_active` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string), `staff` (requête, facultatif, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedSalaryContractList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — contrats de salaire. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/salary-contracts/`

- **URL de production :** <https://api.codegrowthalive.com/api/salary-contracts/>
- **Résumé :** Créer — contrats de salaire
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `SalaryContract` — `school` *, `staff` *, `base_amount` *, `currency` *, `start_date` *, `end_date`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `SalaryContract` — `school` *, `staff` *, `base_amount` *, `currency` *, `start_date` *, `end_date`, `is_active`; `multipart/form-data` (obligatoire) : `SalaryContract` — `school` *, `staff` *, `base_amount` *, `currency` *, `start_date` *, `end_date`, `is_active`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `SalaryContract` — `id` *, `school` *, `staff` *, `base_amount` *, `currency` *, `start_date` *, `end_date`, `is_active`, `created_at` *, `updated_at` *
- **Description :** Créer — contrats de salaire. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/salary-contracts/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/salary-contracts/{id}/>
- **Résumé :** Consulter — contrats de salaire
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SalaryContract` — `id` *, `school` *, `staff` *, `base_amount` *, `currency` *, `start_date` *, `end_date`, `is_active`, `created_at` *, `updated_at` *
- **Description :** Consulter — contrats de salaire. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/salary-contracts/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/salary-contracts/{id}/>
- **Résumé :** Remplacer — contrats de salaire
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `SalaryContract` — `school` *, `staff` *, `base_amount` *, `currency` *, `start_date` *, `end_date`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `SalaryContract` — `school` *, `staff` *, `base_amount` *, `currency` *, `start_date` *, `end_date`, `is_active`; `multipart/form-data` (obligatoire) : `SalaryContract` — `school` *, `staff` *, `base_amount` *, `currency` *, `start_date` *, `end_date`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SalaryContract` — `id` *, `school` *, `staff` *, `base_amount` *, `currency` *, `start_date` *, `end_date`, `is_active`, `created_at` *, `updated_at` *
- **Description :** Remplacer — contrats de salaire. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/salary-contracts/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/salary-contracts/{id}/>
- **Résumé :** Mettre à jour — contrats de salaire
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedSalaryContract` — `school`, `staff`, `base_amount`, `currency`, `start_date`, `end_date`, `is_active`; `application/x-www-form-urlencoded` (facultatif) : `PatchedSalaryContract` — `school`, `staff`, `base_amount`, `currency`, `start_date`, `end_date`, `is_active`; `multipart/form-data` (facultatif) : `PatchedSalaryContract` — `school`, `staff`, `base_amount`, `currency`, `start_date`, `end_date`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SalaryContract` — `id` *, `school` *, `staff` *, `base_amount` *, `currency` *, `start_date` *, `end_date`, `is_active`, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — contrats de salaire. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/salary-contracts/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/salary-contracts/{id}/>
- **Résumé :** Supprimer — contrats de salaire
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — contrats de salaire. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Demandes d'approbation

### `GET /api/approval-requests/`

- **URL de production :** <https://api.codegrowthalive.com/api/approval-requests/>
- **Résumé :** Lister — demandes d'approbation
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedApprovalRequestList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — demandes d'approbation. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/approval-requests/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/approval-requests/{id}/>
- **Résumé :** Consulter — demandes d'approbation
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ApprovalRequest` — `id` *, `school` *, `action` *, `action_display` *, `entity` *, `entity_id` *, `entity_repr` *, `payload` *, `reason` *, `status` *, `status_display` *, `requested_by` *, `requested_by_name` *, `requested_at` *, `decided_by` *, `decided_by_name` *, `decided_at` *, `decision_note` *, `result` *
- **Description :** Consulter — demandes d'approbation. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/approval-requests/{id}/approve/`

- **URL de production :** <https://api.codegrowthalive.com/api/approval-requests/{id}/approve/>
- **Résumé :** Approuver une demande
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, string)
- **Corps :** `application/json` (facultatif) : `ApprovalDecision` — `note`; `application/x-www-form-urlencoded` (facultatif) : `ApprovalDecision` — `note`; `multipart/form-data` (facultatif) : `ApprovalDecision` — `note`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ApprovalRequest` — `id` *, `school` *, `action` *, `action_display` *, `entity` *, `entity_id` *, `entity_repr` *, `payload` *, `reason` *, `status` *, `status_display` *, `requested_by` *, `requested_by_name` *, `requested_at` *, `decided_by` *, `decided_by_name` *, `decided_at` *, `decision_note` *, `result` *
- **Description :** Approuve la demande et exécute l'opération demandée (permission `approvals.decide`).

### `POST /api/approval-requests/{id}/cancel/`

- **URL de production :** <https://api.codegrowthalive.com/api/approval-requests/{id}/cancel/>
- **Résumé :** Annuler ma demande
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ApprovalRequest` — `id` *, `school` *, `action` *, `action_display` *, `entity` *, `entity_id` *, `entity_repr` *, `payload` *, `reason` *, `status` *, `status_display` *, `requested_by` *, `requested_by_name` *, `requested_at` *, `decided_by` *, `decided_by_name` *, `decided_at` *, `decision_note` *, `result` *
- **Description :** Annule une demande en attente créée par le compte connecté.

### `POST /api/approval-requests/{id}/reject/`

- **URL de production :** <https://api.codegrowthalive.com/api/approval-requests/{id}/reject/>
- **Résumé :** Rejeter une demande
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, string)
- **Corps :** `application/json` (facultatif) : `ApprovalDecision` — `note`; `application/x-www-form-urlencoded` (facultatif) : `ApprovalDecision` — `note`; `multipart/form-data` (facultatif) : `ApprovalDecision` — `note`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ApprovalRequest` — `id` *, `school` *, `action` *, `action_display` *, `entity` *, `entity_id` *, `entity_repr` *, `payload` *, `reason` *, `status` *, `status_display` *, `requested_by` *, `requested_by_name` *, `requested_at` *, `decided_by` *, `decided_by_name` *, `decided_at` *, `decision_note` *, `result` *
- **Description :** Rejette la demande sans exécuter l'opération (permission `approvals.decide`).

## Dettes scolaires

### `GET /api/debts/`

- **URL de production :** <https://api.codegrowthalive.com/api/debts/>
- **Résumé :** Lister — dettes scolaires
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `currency` (requête, facultatif, valeurs : `CDF`, `USD`), `fee_item` (requête, facultatif, integer), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school_year` (requête, facultatif, integer), `search` (requête, facultatif, string), `student` (requête, facultatif, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedStudentDebtList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — dettes scolaires. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/debts/`

- **URL de production :** <https://api.codegrowthalive.com/api/debts/>
- **Résumé :** Créer — dettes scolaires
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `StudentDebt` — `student` *, `fee_item` *, `school_year` *, `amount_due` *, `currency` *, `discount_amount`, `discount_reason`; `application/x-www-form-urlencoded` (obligatoire) : `StudentDebt` — `student` *, `fee_item` *, `school_year` *, `amount_due` *, `currency` *, `discount_amount`, `discount_reason`; `multipart/form-data` (obligatoire) : `StudentDebt` — `student` *, `fee_item` *, `school_year` *, `amount_due` *, `currency` *, `discount_amount`, `discount_reason`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `StudentDebt` — `id` *, `student` *, `fee_item` *, `fee_item_label` *, `school_year` *, `amount_due` *, `currency` *, `discount_amount`, `discount_reason`, `discount_approved_by` *, `net_due` *, `amount_paid` *, `remaining` *, `solvency_status` *, `created_at` *, `updated_at` *
- **Description :** Créer — dettes scolaires. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/debts/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/debts/{id}/>
- **Résumé :** Consulter — dettes scolaires
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `StudentDebt` — `id` *, `student` *, `fee_item` *, `fee_item_label` *, `school_year` *, `amount_due` *, `currency` *, `discount_amount`, `discount_reason`, `discount_approved_by` *, `net_due` *, `amount_paid` *, `remaining` *, `solvency_status` *, `created_at` *, `updated_at` *
- **Description :** Consulter — dettes scolaires. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/debts/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/debts/{id}/>
- **Résumé :** Remplacer — dettes scolaires
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `StudentDebt` — `student` *, `fee_item` *, `school_year` *, `amount_due` *, `currency` *, `discount_amount`, `discount_reason`; `application/x-www-form-urlencoded` (obligatoire) : `StudentDebt` — `student` *, `fee_item` *, `school_year` *, `amount_due` *, `currency` *, `discount_amount`, `discount_reason`; `multipart/form-data` (obligatoire) : `StudentDebt` — `student` *, `fee_item` *, `school_year` *, `amount_due` *, `currency` *, `discount_amount`, `discount_reason`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `StudentDebt` — `id` *, `student` *, `fee_item` *, `fee_item_label` *, `school_year` *, `amount_due` *, `currency` *, `discount_amount`, `discount_reason`, `discount_approved_by` *, `net_due` *, `amount_paid` *, `remaining` *, `solvency_status` *, `created_at` *, `updated_at` *
- **Description :** Remplacer — dettes scolaires. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/debts/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/debts/{id}/>
- **Résumé :** Mettre à jour — dettes scolaires
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedStudentDebt` — `student`, `fee_item`, `school_year`, `amount_due`, `currency`, `discount_amount`, `discount_reason`; `application/x-www-form-urlencoded` (facultatif) : `PatchedStudentDebt` — `student`, `fee_item`, `school_year`, `amount_due`, `currency`, `discount_amount`, `discount_reason`; `multipart/form-data` (facultatif) : `PatchedStudentDebt` — `student`, `fee_item`, `school_year`, `amount_due`, `currency`, `discount_amount`, `discount_reason`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `StudentDebt` — `id` *, `student` *, `fee_item` *, `fee_item_label` *, `school_year` *, `amount_due` *, `currency` *, `discount_amount`, `discount_reason`, `discount_approved_by` *, `net_due` *, `amount_paid` *, `remaining` *, `solvency_status` *, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — dettes scolaires. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/debts/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/debts/{id}/>
- **Résumé :** Supprimer — dettes scolaires
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — dettes scolaires. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/debts/{id}/discount/`

- **URL de production :** <https://api.codegrowthalive.com/api/debts/{id}/discount/>
- **Résumé :** Appliquer une remise à une dette
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `StudentDebt` — `student` *, `fee_item` *, `school_year` *, `amount_due` *, `currency` *, `discount_amount`, `discount_reason`; `application/x-www-form-urlencoded` (obligatoire) : `StudentDebt` — `student` *, `fee_item` *, `school_year` *, `amount_due` *, `currency` *, `discount_amount`, `discount_reason`; `multipart/form-data` (obligatoire) : `StudentDebt` — `student` *, `fee_item` *, `school_year` *, `amount_due` *, `currency` *, `discount_amount`, `discount_reason`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `StudentDebt` — `id` *, `student` *, `fee_item` *, `fee_item_label` *, `school_year` *, `amount_due` *, `currency` *, `discount_amount`, `discount_reason`, `discount_approved_by` *, `net_due` *, `amount_paid` *, `remaining` *, `solvency_status` *, `created_at` *, `updated_at` *
- **Description :** Enregistre une remise sur la dette ciblée sous réserve des contrôles et autorisations métier.

## Directions

### `GET /api/directions/`

- **URL de production :** <https://api.codegrowthalive.com/api/directions/>
- **Résumé :** Lister — directions
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `code` (requête, facultatif, valeurs : `KINDERGARTEN`, `PRIMARY`, `SECONDARY`), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedDirectionList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — directions. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/directions/`

- **URL de production :** <https://api.codegrowthalive.com/api/directions/>
- **Résumé :** Créer — directions
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Direction` — `school` *, `code` *, `name` *, `description`; `application/x-www-form-urlencoded` (obligatoire) : `Direction` — `school` *, `code` *, `name` *, `description`; `multipart/form-data` (obligatoire) : `Direction` — `school` *, `code` *, `name` *, `description`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Direction` — `id` *, `school` *, `code` *, `name` *, `description`, `created_at` *, `updated_at` *
- **Description :** Créer — directions. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/directions/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/directions/{id}/>
- **Résumé :** Consulter — directions
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Direction` — `id` *, `school` *, `code` *, `name` *, `description`, `created_at` *, `updated_at` *
- **Description :** Consulter — directions. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/directions/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/directions/{id}/>
- **Résumé :** Remplacer — directions
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Direction` — `school` *, `code` *, `name` *, `description`; `application/x-www-form-urlencoded` (obligatoire) : `Direction` — `school` *, `code` *, `name` *, `description`; `multipart/form-data` (obligatoire) : `Direction` — `school` *, `code` *, `name` *, `description`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Direction` — `id` *, `school` *, `code` *, `name` *, `description`, `created_at` *, `updated_at` *
- **Description :** Remplacer — directions. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/directions/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/directions/{id}/>
- **Résumé :** Mettre à jour — directions
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedDirection` — `school`, `code`, `name`, `description`; `application/x-www-form-urlencoded` (facultatif) : `PatchedDirection` — `school`, `code`, `name`, `description`; `multipart/form-data` (facultatif) : `PatchedDirection` — `school`, `code`, `name`, `description`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Direction` — `id` *, `school` *, `code` *, `name` *, `description`, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — directions. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/directions/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/directions/{id}/>
- **Résumé :** Supprimer — directions
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — directions. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Données publiques

### `GET /api/public/app-info/`

- **URL de production :** <https://api.codegrowthalive.com/api/public/app-info/>
- **Résumé :** Consulter les informations de l'application
- **Accès :** Voir les règles d’accès dans Swagger.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Renvoie le nom, la version, l'environnement et les logos de l'application déployée.

### `GET /api/public/plans/`

- **URL de production :** <https://api.codegrowthalive.com/api/public/plans/>
- **Résumé :** Lister — forfaits
- **Accès :** Voir les règles d’accès dans Swagger.
- **Paramètres :** `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedPublicPlanList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — forfaits. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/public/schools/`

- **URL de production :** <https://api.codegrowthalive.com/api/public/schools/>
- **Résumé :** Lister — établissements
- **Accès :** Voir les règles d’accès dans Swagger.
- **Paramètres :** `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedPublicSchoolList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — établissements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Espace caissier

### `GET /api/cashier/classes/`

- **URL de production :** <https://api.codegrowthalive.com/api/cashier/classes/>
- **Résumé :** Lister — classes
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `direction` (requête, facultatif, integer), `level` (requête, facultatif, string), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedCashierClassList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — classes. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/cashier/classes/`

- **URL de production :** <https://api.codegrowthalive.com/api/cashier/classes/>
- **Résumé :** Créer — classes
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `CashierClass` — `name` *, `level`, `option`, `direction` *; `application/x-www-form-urlencoded` (obligatoire) : `CashierClass` — `name` *, `level`, `option`, `direction` *; `multipart/form-data` (obligatoire) : `CashierClass` — `name` *, `level`, `option`, `direction` *
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `CashierClass` — `id` *, `name` *, `level`, `option`, `direction` *, `direction_name` *
- **Description :** Créer — classes. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/cashier/classes/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/cashier/classes/{id}/>
- **Résumé :** Consulter — classes
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `CashierClass` — `id` *, `name` *, `level`, `option`, `direction` *, `direction_name` *
- **Description :** Consulter — classes. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/cashier/classes/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/cashier/classes/{id}/>
- **Résumé :** Remplacer — classes
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `CashierClass` — `name` *, `level`, `option`, `direction` *; `application/x-www-form-urlencoded` (obligatoire) : `CashierClass` — `name` *, `level`, `option`, `direction` *; `multipart/form-data` (obligatoire) : `CashierClass` — `name` *, `level`, `option`, `direction` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `CashierClass` — `id` *, `name` *, `level`, `option`, `direction` *, `direction_name` *
- **Description :** Remplacer — classes. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/cashier/students/`

- **URL de production :** <https://api.codegrowthalive.com/api/cashier/students/>
- **Résumé :** Lister — élèves
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `is_active` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedCashierStudentList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — élèves. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/cashier/students/`

- **URL de production :** <https://api.codegrowthalive.com/api/cashier/students/>
- **Résumé :** Créer — élèves
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `CashierStudent` — `matricule` *, `username` *, `first_name`, `last_name`, `school` *, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `CashierStudent` — `matricule` *, `username` *, `first_name`, `last_name`, `school` *, `is_active`; `multipart/form-data` (obligatoire) : `CashierStudent` — `matricule` *, `username` *, `first_name`, `last_name`, `school` *, `is_active`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `CashierStudent` — `id` *, `matricule` *, `username` *, `first_name`, `last_name`, `school` *, `current_class` *, `is_active`
- **Description :** Créer — élèves. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/cashier/students/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/cashier/students/{id}/>
- **Résumé :** Consulter — élèves
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `CashierStudent` — `id` *, `matricule` *, `username` *, `first_name`, `last_name`, `school` *, `current_class` *, `is_active`
- **Description :** Consulter — élèves. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/cashier/students/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/cashier/students/{id}/>
- **Résumé :** Remplacer — élèves
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `CashierStudent` — `matricule` *, `username` *, `first_name`, `last_name`, `school` *, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `CashierStudent` — `matricule` *, `username` *, `first_name`, `last_name`, `school` *, `is_active`; `multipart/form-data` (obligatoire) : `CashierStudent` — `matricule` *, `username` *, `first_name`, `last_name`, `school` *, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `CashierStudent` — `id` *, `matricule` *, `username` *, `first_name`, `last_name`, `school` *, `current_class` *, `is_active`
- **Description :** Remplacer — élèves. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Fiches de paie

### `GET /api/payslips/`

- **URL de production :** <https://api.codegrowthalive.com/api/payslips/>
- **Résumé :** Lister — fiches de paie
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `currency` (requête, facultatif, valeurs : `CDF`, `USD`), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `period` (requête, facultatif, string), `search` (requête, facultatif, string), `staff` (requête, facultatif, integer), `status` (requête, facultatif, valeurs : `APPROVED`, `DRAFT`, `PAID`)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedPayslipList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — fiches de paie. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/payslips/`

- **URL de production :** <https://api.codegrowthalive.com/api/payslips/>
- **Résumé :** Créer — fiches de paie
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Payslip` — `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `currency` *; `application/x-www-form-urlencoded` (obligatoire) : `Payslip` — `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `currency` *; `multipart/form-data` (obligatoire) : `Payslip` — `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `currency` *
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Payslip` — `id` *, `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `net` *, `currency` *, `status` *, `number` *, `transaction` *, `lines` *, `created_at` *, `updated_at` *
- **Description :** Créer — fiches de paie. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/payslips/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/payslips/{id}/>
- **Résumé :** Consulter — fiches de paie
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Payslip` — `id` *, `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `net` *, `currency` *, `status` *, `number` *, `transaction` *, `lines` *, `created_at` *, `updated_at` *
- **Description :** Consulter — fiches de paie. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/payslips/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/payslips/{id}/>
- **Résumé :** Remplacer — fiches de paie
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Payslip` — `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `currency` *; `application/x-www-form-urlencoded` (obligatoire) : `Payslip` — `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `currency` *; `multipart/form-data` (obligatoire) : `Payslip` — `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `currency` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Payslip` — `id` *, `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `net` *, `currency` *, `status` *, `number` *, `transaction` *, `lines` *, `created_at` *, `updated_at` *
- **Description :** Remplacer — fiches de paie. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/payslips/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/payslips/{id}/>
- **Résumé :** Mettre à jour — fiches de paie
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedPayslip` — `school`, `staff`, `period`, `gross`, `deductions`, `advance_recovered`, `currency`; `application/x-www-form-urlencoded` (facultatif) : `PatchedPayslip` — `school`, `staff`, `period`, `gross`, `deductions`, `advance_recovered`, `currency`; `multipart/form-data` (facultatif) : `PatchedPayslip` — `school`, `staff`, `period`, `gross`, `deductions`, `advance_recovered`, `currency`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Payslip` — `id` *, `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `net` *, `currency` *, `status` *, `number` *, `transaction` *, `lines` *, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — fiches de paie. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/payslips/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/payslips/{id}/>
- **Résumé :** Supprimer — fiches de paie
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — fiches de paie. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/payslips/{id}/approve/`

- **URL de production :** <https://api.codegrowthalive.com/api/payslips/{id}/approve/>
- **Résumé :** Approuver une fiche de paie
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Payslip` — `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `currency` *; `application/x-www-form-urlencoded` (obligatoire) : `Payslip` — `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `currency` *; `multipart/form-data` (obligatoire) : `Payslip` — `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `currency` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Payslip` — `id` *, `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `net` *, `currency` *, `status` *, `number` *, `transaction` *, `lines` *, `created_at` *, `updated_at` *
- **Description :** Approuve la fiche de paie ciblée si son état et les autorisations le permettent.

### `POST /api/payslips/{id}/pay/`

- **URL de production :** <https://api.codegrowthalive.com/api/payslips/{id}/pay/>
- **Résumé :** Enregistrer le paiement d'une fiche de paie
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Payslip` — `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `currency` *; `application/x-www-form-urlencoded` (obligatoire) : `Payslip` — `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `currency` *; `multipart/form-data` (obligatoire) : `Payslip` — `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `currency` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Payslip` — `id` *, `school` *, `staff` *, `period` *, `gross`, `deductions`, `advance_recovered`, `net` *, `currency` *, `status` *, `number` *, `transaction` *, `lines` *, `created_at` *, `updated_at` *
- **Description :** Le percepteur paie sur sa caisse une fiche de paie validée par le promoteur (permission `finance.disburse`).

## Fonctionnalités

### `GET /api/features/`

- **URL de production :** <https://api.codegrowthalive.com/api/features/>
- **Résumé :** Lister — fonctionnalités
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedFeatureList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — fonctionnalités. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/features/`

- **URL de production :** <https://api.codegrowthalive.com/api/features/>
- **Résumé :** Créer — fonctionnalités
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Feature` — `code` *, `name` *, `description`, `plans` *; `application/x-www-form-urlencoded` (obligatoire) : `Feature` — `code` *, `name` *, `description`, `plans` *; `multipart/form-data` (obligatoire) : `Feature` — `code` *, `name` *, `description`, `plans` *
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Feature` — `id` *, `code` *, `name` *, `description`, `plans` *
- **Description :** Créer — fonctionnalités. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/features/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/features/{id}/>
- **Résumé :** Consulter — fonctionnalités
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Feature` — `id` *, `code` *, `name` *, `description`, `plans` *
- **Description :** Consulter — fonctionnalités. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/features/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/features/{id}/>
- **Résumé :** Remplacer — fonctionnalités
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Feature` — `code` *, `name` *, `description`, `plans` *; `application/x-www-form-urlencoded` (obligatoire) : `Feature` — `code` *, `name` *, `description`, `plans` *; `multipart/form-data` (obligatoire) : `Feature` — `code` *, `name` *, `description`, `plans` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Feature` — `id` *, `code` *, `name` *, `description`, `plans` *
- **Description :** Remplacer — fonctionnalités. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/features/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/features/{id}/>
- **Résumé :** Mettre à jour — fonctionnalités
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedFeature` — `code`, `name`, `description`, `plans`; `application/x-www-form-urlencoded` (facultatif) : `PatchedFeature` — `code`, `name`, `description`, `plans`; `multipart/form-data` (facultatif) : `PatchedFeature` — `code`, `name`, `description`, `plans`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Feature` — `id` *, `code` *, `name` *, `description`, `plans` *
- **Description :** Mettre à jour — fonctionnalités. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/features/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/features/{id}/>
- **Résumé :** Supprimer — fonctionnalités
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — fonctionnalités. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Forfaits

### `GET /api/plans/`

- **URL de production :** <https://api.codegrowthalive.com/api/plans/>
- **Résumé :** Lister — forfaits
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `billing_cycle` (requête, facultatif, valeurs : `monthly`, `quarterly`, `yearly`), `currency` (requête, facultatif, valeurs : `CDF`, `USD`), `is_active` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedPlanList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — forfaits. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/plans/`

- **URL de production :** <https://api.codegrowthalive.com/api/plans/>
- **Résumé :** Créer — forfaits
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Plan` — `code` *, `name` *, `description`, `price`, `currency`, `billing_cycle`, `max_students`, `max_users`, `is_active`, `sort_order`, `features`; `application/x-www-form-urlencoded` (obligatoire) : `Plan` — `code` *, `name` *, `description`, `price`, `currency`, `billing_cycle`, `max_students`, `max_users`, `is_active`, `sort_order`, `features`; `multipart/form-data` (obligatoire) : `Plan` — `code` *, `name` *, `description`, `price`, `currency`, `billing_cycle`, `max_students`, `max_users`, `is_active`, `sort_order`, `features`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Plan` — `id` *, `code` *, `name` *, `description`, `price`, `currency`, `billing_cycle`, `billing_cycle_display` *, `max_students`, `max_users`, `is_active`, `sort_order`, `features`, `subscriptions_count` *
- **Description :** Créer — forfaits. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/plans/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/plans/{id}/>
- **Résumé :** Consulter — forfaits
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Plan` — `id` *, `code` *, `name` *, `description`, `price`, `currency`, `billing_cycle`, `billing_cycle_display` *, `max_students`, `max_users`, `is_active`, `sort_order`, `features`, `subscriptions_count` *
- **Description :** Consulter — forfaits. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/plans/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/plans/{id}/>
- **Résumé :** Remplacer — forfaits
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Plan` — `code` *, `name` *, `description`, `price`, `currency`, `billing_cycle`, `max_students`, `max_users`, `is_active`, `sort_order`, `features`; `application/x-www-form-urlencoded` (obligatoire) : `Plan` — `code` *, `name` *, `description`, `price`, `currency`, `billing_cycle`, `max_students`, `max_users`, `is_active`, `sort_order`, `features`; `multipart/form-data` (obligatoire) : `Plan` — `code` *, `name` *, `description`, `price`, `currency`, `billing_cycle`, `max_students`, `max_users`, `is_active`, `sort_order`, `features`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Plan` — `id` *, `code` *, `name` *, `description`, `price`, `currency`, `billing_cycle`, `billing_cycle_display` *, `max_students`, `max_users`, `is_active`, `sort_order`, `features`, `subscriptions_count` *
- **Description :** Remplacer — forfaits. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/plans/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/plans/{id}/>
- **Résumé :** Mettre à jour — forfaits
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedPlan` — `code`, `name`, `description`, `price`, `currency`, `billing_cycle`, `max_students`, `max_users`, `is_active`, `sort_order`, `features`; `application/x-www-form-urlencoded` (facultatif) : `PatchedPlan` — `code`, `name`, `description`, `price`, `currency`, `billing_cycle`, `max_students`, `max_users`, `is_active`, `sort_order`, `features`; `multipart/form-data` (facultatif) : `PatchedPlan` — `code`, `name`, `description`, `price`, `currency`, `billing_cycle`, `max_students`, `max_users`, `is_active`, `sort_order`, `features`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Plan` — `id` *, `code` *, `name` *, `description`, `price`, `currency`, `billing_cycle`, `billing_cycle_display` *, `max_students`, `max_users`, `is_active`, `sort_order`, `features`, `subscriptions_count` *
- **Description :** Mettre à jour — forfaits. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/plans/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/plans/{id}/>
- **Résumé :** Supprimer — forfaits
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — forfaits. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Historique des classes

### `GET /api/student-class-histories/`

- **URL de production :** <https://api.codegrowthalive.com/api/student-class-histories/>
- **Résumé :** Lister — historiques de classe
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school_class` (requête, facultatif, integer), `school_year` (requête, facultatif, integer), `search` (requête, facultatif, string), `student` (requête, facultatif, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedStudentClassHistoryList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — historiques de classe. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/student-class-histories/`

- **URL de production :** <https://api.codegrowthalive.com/api/student-class-histories/>
- **Résumé :** Créer — historiques de classe
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `StudentClassHistory` — `student` *, `school_class` *, `school_year` *, `start_date` *, `end_date`; `application/x-www-form-urlencoded` (obligatoire) : `StudentClassHistory` — `student` *, `school_class` *, `school_year` *, `start_date` *, `end_date`; `multipart/form-data` (obligatoire) : `StudentClassHistory` — `student` *, `school_class` *, `school_year` *, `start_date` *, `end_date`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `StudentClassHistory` — `id` *, `student` *, `school_class` *, `class_name` *, `class_level` *, `direction` *, `school_year` *, `school_year_name` *, `start_date` *, `end_date`
- **Description :** Créer — historiques de classe. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/student-class-histories/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/student-class-histories/{id}/>
- **Résumé :** Consulter — historiques de classe
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `StudentClassHistory` — `id` *, `student` *, `school_class` *, `class_name` *, `class_level` *, `direction` *, `school_year` *, `school_year_name` *, `start_date` *, `end_date`
- **Description :** Consulter — historiques de classe. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/student-class-histories/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/student-class-histories/{id}/>
- **Résumé :** Remplacer — historiques de classe
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `StudentClassHistory` — `student` *, `school_class` *, `school_year` *, `start_date` *, `end_date`; `application/x-www-form-urlencoded` (obligatoire) : `StudentClassHistory` — `student` *, `school_class` *, `school_year` *, `start_date` *, `end_date`; `multipart/form-data` (obligatoire) : `StudentClassHistory` — `student` *, `school_class` *, `school_year` *, `start_date` *, `end_date`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `StudentClassHistory` — `id` *, `student` *, `school_class` *, `class_name` *, `class_level` *, `direction` *, `school_year` *, `school_year_name` *, `start_date` *, `end_date`
- **Description :** Remplacer — historiques de classe. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/student-class-histories/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/student-class-histories/{id}/>
- **Résumé :** Mettre à jour — historiques de classe
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedStudentClassHistory` — `student`, `school_class`, `school_year`, `start_date`, `end_date`; `application/x-www-form-urlencoded` (facultatif) : `PatchedStudentClassHistory` — `student`, `school_class`, `school_year`, `start_date`, `end_date`; `multipart/form-data` (facultatif) : `PatchedStudentClassHistory` — `student`, `school_class`, `school_year`, `start_date`, `end_date`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `StudentClassHistory` — `id` *, `student` *, `school_class` *, `class_name` *, `class_level` *, `direction` *, `school_year` *, `school_year_name` *, `start_date` *, `end_date`
- **Description :** Mettre à jour — historiques de classe. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/student-class-histories/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/student-class-histories/{id}/>
- **Résumé :** Supprimer — historiques de classe
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — historiques de classe. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Imports en masse

### `GET /api/bulk/imports/`

- **URL de production :** <https://api.codegrowthalive.com/api/bulk/imports/>
- **Résumé :** Lister les imports récents
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : Liste de `BulkImportJob` — `id` *, `kind` *, `filename` *, `status` *, `summary`, `created_at` *, `updated_at` *, `rows` *
- **Description :** Renvoie jusqu'aux 50 travaux d'import les plus récents pour l'établissement sélectionné.

### `POST /api/bulk/imports/`

- **URL de production :** <https://api.codegrowthalive.com/api/bulk/imports/>
- **Résumé :** Prévisualiser un import CSV
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `multipart/form-data` (obligatoire) : `BulkImportRequest` — `kind` *, `file` *, `school`; `application/x-www-form-urlencoded` (obligatoire) : `BulkImportRequest` — `kind` *, `file` *, `school`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `BulkImportJob` — `id` *, `kind` *, `filename` *, `status` *, `summary`, `created_at` *, `updated_at` *, `rows` *
- **Description :** Valide un fichier CSV et crée un aperçu ligne par ligne sans importer immédiatement les enregistrements.

### `GET /api/bulk/imports/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/bulk/imports/{id}/>
- **Résumé :** Consulter — Imports en masse
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `BulkImportJob` — `id` *, `kind` *, `filename` *, `status` *, `summary`, `created_at` *, `updated_at` *, `rows` *
- **Description :** Consulter — Imports en masse. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/bulk/imports/{id}/commit/`

- **URL de production :** <https://api.codegrowthalive.com/api/bulk/imports/{id}/commit/>
- **Résumé :** Créer — Imports en masse
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : object; `application/x-www-form-urlencoded` (facultatif) : object; `multipart/form-data` (facultatif) : object
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `BulkImportJob` — `id` *, `kind` *, `filename` *, `status` *, `summary`, `created_at` *, `updated_at` *, `rows` *
- **Description :** Créer — Imports en masse. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/bulk/imports/{id}/rows/{row_number}/`

- **URL de production :** <https://api.codegrowthalive.com/api/bulk/imports/{id}/rows/{row_number}/>
- **Résumé :** Mettre à jour — Imports en masse
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer), `row_number` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : object; `application/x-www-form-urlencoded` (facultatif) : object; `multipart/form-data` (facultatif) : object
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `BulkImportJob` — `id` *, `kind` *, `filename` *, `status` *, `summary`, `created_at` *, `updated_at` *, `rows` *
- **Description :** Mettre à jour — Imports en masse. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Journal d'audit

### `GET /api/audit/`

- **URL de production :** <https://api.codegrowthalive.com/api/audit/>
- **Résumé :** Lister — Journal d'audit
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `action` (requête, facultatif, string), `entity` (requête, facultatif, string), `entity_id` (requête, facultatif, string), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string), `user` (requête, facultatif, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedAuditLogList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — Journal d'audit. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/audit/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/audit/{id}/>
- **Résumé :** Consulter — Journal d'audit
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `AuditLog` — `id` *, `user`, `school`, `action` *, `entity` *, `entity_id` *, `before`, `after`, `ip`, `timestamp` *
- **Description :** Consulter — Journal d'audit. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Lignes de paie

### `GET /api/payslip-lines/`

- **URL de production :** <https://api.codegrowthalive.com/api/payslip-lines/>
- **Résumé :** Lister — lignes de paie
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `payslip` (requête, facultatif, integer), `search` (requête, facultatif, string), `type` (requête, facultatif, valeurs : `DEDUCTION`, `EARNING`)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedPayslipLineList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — lignes de paie. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/payslip-lines/`

- **URL de production :** <https://api.codegrowthalive.com/api/payslip-lines/>
- **Résumé :** Créer — lignes de paie
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `PayslipLine` — `payslip` *, `label` *, `type` *, `amount` *; `application/x-www-form-urlencoded` (obligatoire) : `PayslipLine` — `payslip` *, `label` *, `type` *, `amount` *; `multipart/form-data` (obligatoire) : `PayslipLine` — `payslip` *, `label` *, `type` *, `amount` *
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `PayslipLine` — `id` *, `payslip` *, `label` *, `type` *, `amount` *
- **Description :** Créer — lignes de paie. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/payslip-lines/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/payslip-lines/{id}/>
- **Résumé :** Consulter — lignes de paie
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PayslipLine` — `id` *, `payslip` *, `label` *, `type` *, `amount` *
- **Description :** Consulter — lignes de paie. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/payslip-lines/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/payslip-lines/{id}/>
- **Résumé :** Remplacer — lignes de paie
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `PayslipLine` — `payslip` *, `label` *, `type` *, `amount` *; `application/x-www-form-urlencoded` (obligatoire) : `PayslipLine` — `payslip` *, `label` *, `type` *, `amount` *; `multipart/form-data` (obligatoire) : `PayslipLine` — `payslip` *, `label` *, `type` *, `amount` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PayslipLine` — `id` *, `payslip` *, `label` *, `type` *, `amount` *
- **Description :** Remplacer — lignes de paie. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/payslip-lines/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/payslip-lines/{id}/>
- **Résumé :** Mettre à jour — lignes de paie
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedPayslipLine` — `payslip`, `label`, `type`, `amount`; `application/x-www-form-urlencoded` (facultatif) : `PatchedPayslipLine` — `payslip`, `label`, `type`, `amount`; `multipart/form-data` (facultatif) : `PatchedPayslipLine` — `payslip`, `label`, `type`, `amount`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PayslipLine` — `id` *, `payslip` *, `label` *, `type` *, `amount` *
- **Description :** Mettre à jour — lignes de paie. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/payslip-lines/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/payslip-lines/{id}/>
- **Résumé :** Supprimer — lignes de paie
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — lignes de paie. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Mon compte

### `GET /api/me/`

- **URL de production :** <https://api.codegrowthalive.com/api/me/>
- **Résumé :** Consulter mon profil
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Me` — `id` *, `username` *, `email` *, `first_name`, `last_name`, `role` *, `role_display` *, `effective_role` *, `phone`, `sexe`, `address`, `is_active` *, `must_change_password` *, `is_platform_admin` *, `permissions` *, `active_school` *, `active_school_year` *, `schools` *
- **Description :** Renvoie le profil authentifié, son rôle effectif et ses périmètres d'établissement.

### `PATCH /api/me/`

- **URL de production :** <https://api.codegrowthalive.com/api/me/>
- **Résumé :** Modifier mon profil
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (facultatif) : `PatchedMe` — `email`, `first_name`, `last_name`, `phone`, `sexe`, `address`; `application/x-www-form-urlencoded` (facultatif) : `PatchedMe` — `email`, `first_name`, `last_name`, `phone`, `sexe`, `address`; `multipart/form-data` (facultatif) : `PatchedMe` — `email`, `first_name`, `last_name`, `phone`, `sexe`, `address`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Me` — `id` *, `username` *, `email` *, `first_name`, `last_name`, `role` *, `role_display` *, `effective_role` *, `phone`, `sexe`, `address`, `is_active` *, `must_change_password` *, `is_platform_admin` *, `permissions` *, `active_school` *, `active_school_year` *, `schools` *
- **Description :** Met à jour les champs de profil modifiables du compte authentifié.

### `POST /api/me/active-school/`

- **URL de production :** <https://api.codegrowthalive.com/api/me/active-school/>
- **Résumé :** Choisir l'établissement actif
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `ActiveSchool` — `school` *; `application/x-www-form-urlencoded` (obligatoire) : `ActiveSchool` — `school` *; `multipart/form-data` (obligatoire) : `ActiveSchool` — `school` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ActiveSchool` — `school` *
- **Description :** Sélectionne un établissement auquel le compte a accès et mémorise ce choix dans la session.

### `DELETE /api/me/active-school/`

- **URL de production :** <https://api.codegrowthalive.com/api/me/active-school/>
- **Résumé :** Réinitialiser l'établissement actif
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Efface le choix d'établissement actif de la session.

### `POST /api/me/active-school-year/`

- **URL de production :** <https://api.codegrowthalive.com/api/me/active-school-year/>
- **Résumé :** Choisir l'année scolaire active
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `ActiveSchoolYearRequest` — `school_year` *; `application/x-www-form-urlencoded` (obligatoire) : `ActiveSchoolYearRequest` — `school_year` *; `multipart/form-data` (obligatoire) : `ActiveSchoolYearRequest` — `school_year` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Mémorise dans la session l'année scolaire utilisée pour filtrer les listes.

### `DELETE /api/me/active-school-year/`

- **URL de production :** <https://api.codegrowthalive.com/api/me/active-school-year/>
- **Résumé :** Réinitialiser l'année scolaire active
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Efface le choix d'année scolaire de la session.

## Paramètres d'établissement

### `GET /api/settings/`

- **URL de production :** <https://api.codegrowthalive.com/api/settings/>
- **Résumé :** Lister — paramètres d'établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedSchoolSettingsList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — paramètres d'établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/settings/`

- **URL de production :** <https://api.codegrowthalive.com/api/settings/>
- **Résumé :** Créer — paramètres d'établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `SchoolSettings` — `school` *, `outflow_approval_mode`, `outflow_approval_threshold_usd`, `outflow_approval_threshold_cdf`, `sensitive_actions_require_approval`, `revenue_split_personnel`, `overpayment_policy`, `paper_size`, `paper_width_mm`, `paper_height_mm`, `show_logo_on_documents`, `document_header`, `document_footer`; `application/x-www-form-urlencoded` (obligatoire) : `SchoolSettings` — `school` *, `outflow_approval_mode`, `outflow_approval_threshold_usd`, `outflow_approval_threshold_cdf`, `sensitive_actions_require_approval`, `revenue_split_personnel`, `overpayment_policy`, `paper_size`, `paper_width_mm`, `paper_height_mm`, `show_logo_on_documents`, `document_header`, `document_footer`; `multipart/form-data` (obligatoire) : `SchoolSettings` — `school` *, `outflow_approval_mode`, `outflow_approval_threshold_usd`, `outflow_approval_threshold_cdf`, `sensitive_actions_require_approval`, `revenue_split_personnel`, `overpayment_policy`, `paper_size`, `paper_width_mm`, `paper_height_mm`, `show_logo_on_documents`, `document_header`, `document_footer`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `SchoolSettings` — `id` *, `school` *, `outflow_approval_mode`, `outflow_approval_threshold_usd`, `outflow_approval_threshold_cdf`, `sensitive_actions_require_approval`, `revenue_split_personnel`, `revenue_split_operations` *, `overpayment_policy`, `paper_size`, `paper_width_mm`, `paper_height_mm`, `show_logo_on_documents`, `document_header`, `document_footer`
- **Description :** Créer — paramètres d'établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/settings/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/settings/{id}/>
- **Résumé :** Consulter — paramètres d'établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SchoolSettings` — `id` *, `school` *, `outflow_approval_mode`, `outflow_approval_threshold_usd`, `outflow_approval_threshold_cdf`, `sensitive_actions_require_approval`, `revenue_split_personnel`, `revenue_split_operations` *, `overpayment_policy`, `paper_size`, `paper_width_mm`, `paper_height_mm`, `show_logo_on_documents`, `document_header`, `document_footer`
- **Description :** Consulter — paramètres d'établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/settings/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/settings/{id}/>
- **Résumé :** Remplacer — paramètres d'établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `SchoolSettings` — `school` *, `outflow_approval_mode`, `outflow_approval_threshold_usd`, `outflow_approval_threshold_cdf`, `sensitive_actions_require_approval`, `revenue_split_personnel`, `overpayment_policy`, `paper_size`, `paper_width_mm`, `paper_height_mm`, `show_logo_on_documents`, `document_header`, `document_footer`; `application/x-www-form-urlencoded` (obligatoire) : `SchoolSettings` — `school` *, `outflow_approval_mode`, `outflow_approval_threshold_usd`, `outflow_approval_threshold_cdf`, `sensitive_actions_require_approval`, `revenue_split_personnel`, `overpayment_policy`, `paper_size`, `paper_width_mm`, `paper_height_mm`, `show_logo_on_documents`, `document_header`, `document_footer`; `multipart/form-data` (obligatoire) : `SchoolSettings` — `school` *, `outflow_approval_mode`, `outflow_approval_threshold_usd`, `outflow_approval_threshold_cdf`, `sensitive_actions_require_approval`, `revenue_split_personnel`, `overpayment_policy`, `paper_size`, `paper_width_mm`, `paper_height_mm`, `show_logo_on_documents`, `document_header`, `document_footer`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SchoolSettings` — `id` *, `school` *, `outflow_approval_mode`, `outflow_approval_threshold_usd`, `outflow_approval_threshold_cdf`, `sensitive_actions_require_approval`, `revenue_split_personnel`, `revenue_split_operations` *, `overpayment_policy`, `paper_size`, `paper_width_mm`, `paper_height_mm`, `show_logo_on_documents`, `document_header`, `document_footer`
- **Description :** Remplacer — paramètres d'établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/settings/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/settings/{id}/>
- **Résumé :** Mettre à jour — paramètres d'établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedSchoolSettings` — `school`, `outflow_approval_mode`, `outflow_approval_threshold_usd`, `outflow_approval_threshold_cdf`, `sensitive_actions_require_approval`, `revenue_split_personnel`, `overpayment_policy`, `paper_size`, `paper_width_mm`, `paper_height_mm`, `show_logo_on_documents`, `document_header`, `document_footer`; `application/x-www-form-urlencoded` (facultatif) : `PatchedSchoolSettings` — `school`, `outflow_approval_mode`, `outflow_approval_threshold_usd`, `outflow_approval_threshold_cdf`, `sensitive_actions_require_approval`, `revenue_split_personnel`, `overpayment_policy`, `paper_size`, `paper_width_mm`, `paper_height_mm`, `show_logo_on_documents`, `document_header`, `document_footer`; `multipart/form-data` (facultatif) : `PatchedSchoolSettings` — `school`, `outflow_approval_mode`, `outflow_approval_threshold_usd`, `outflow_approval_threshold_cdf`, `sensitive_actions_require_approval`, `revenue_split_personnel`, `overpayment_policy`, `paper_size`, `paper_width_mm`, `paper_height_mm`, `show_logo_on_documents`, `document_header`, `document_footer`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SchoolSettings` — `id` *, `school` *, `outflow_approval_mode`, `outflow_approval_threshold_usd`, `outflow_approval_threshold_cdf`, `sensitive_actions_require_approval`, `revenue_split_personnel`, `revenue_split_operations` *, `overpayment_policy`, `paper_size`, `paper_width_mm`, `paper_height_mm`, `show_logo_on_documents`, `document_header`, `document_footer`
- **Description :** Mettre à jour — paramètres d'établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/settings/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/settings/{id}/>
- **Résumé :** Supprimer — paramètres d'établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — paramètres d'établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/settings/current/`

- **URL de production :** <https://api.codegrowthalive.com/api/settings/current/>
- **Résumé :** Lister — Paramètres d'établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SchoolSettings` — `id` *, `school` *, `outflow_approval_mode`, `outflow_approval_threshold_usd`, `outflow_approval_threshold_cdf`, `sensitive_actions_require_approval`, `revenue_split_personnel`, `revenue_split_operations` *, `overpayment_policy`, `paper_size`, `paper_width_mm`, `paper_height_mm`, `show_logo_on_documents`, `document_header`, `document_footer`
- **Description :** Lister — Paramètres d'établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Personnel

### `GET /api/staff/`

- **URL de production :** <https://api.codegrowthalive.com/api/staff/>
- **Résumé :** Lister — membres du personnel
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `direction` (requête, facultatif, integer), `is_active` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string), `staff_type` (requête, facultatif, valeurs : `admin`, `support`, `teacher`)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedStaffList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — membres du personnel. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/staff/`

- **URL de production :** <https://api.codegrowthalive.com/api/staff/>
- **Résumé :** Créer — membres du personnel
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Staff` — `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `employee_number` *, `staff_type`, `school` *, `direction`, `hire_date`, `photo`, `password`; `application/x-www-form-urlencoded` (obligatoire) : `Staff` — `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `employee_number` *, `staff_type`, `school` *, `direction`, `hire_date`, `photo`, `password`; `multipart/form-data` (obligatoire) : `Staff` — `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `employee_number` *, `staff_type`, `school` *, `direction`, `hire_date`, `photo`, `password`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Staff` — `id` *, `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `employee_number` *, `staff_type`, `school` *, `direction`, `hire_date`, `photo`
- **Description :** Créer — membres du personnel. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/staff/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/staff/{id}/>
- **Résumé :** Consulter — membres du personnel
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Staff` — `id` *, `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `employee_number` *, `staff_type`, `school` *, `direction`, `hire_date`, `photo`
- **Description :** Consulter — membres du personnel. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/staff/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/staff/{id}/>
- **Résumé :** Remplacer — membres du personnel
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Staff` — `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `employee_number` *, `staff_type`, `school` *, `direction`, `hire_date`, `photo`, `password`; `application/x-www-form-urlencoded` (obligatoire) : `Staff` — `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `employee_number` *, `staff_type`, `school` *, `direction`, `hire_date`, `photo`, `password`; `multipart/form-data` (obligatoire) : `Staff` — `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `employee_number` *, `staff_type`, `school` *, `direction`, `hire_date`, `photo`, `password`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Staff` — `id` *, `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `employee_number` *, `staff_type`, `school` *, `direction`, `hire_date`, `photo`
- **Description :** Remplacer — membres du personnel. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/staff/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/staff/{id}/>
- **Résumé :** Mettre à jour — membres du personnel
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedStaff` — `username`, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `employee_number`, `staff_type`, `school`, `direction`, `hire_date`, `photo`, `password`; `application/x-www-form-urlencoded` (facultatif) : `PatchedStaff` — `username`, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `employee_number`, `staff_type`, `school`, `direction`, `hire_date`, `photo`, `password`; `multipart/form-data` (facultatif) : `PatchedStaff` — `username`, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `employee_number`, `staff_type`, `school`, `direction`, `hire_date`, `photo`, `password`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Staff` — `id` *, `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `employee_number` *, `staff_type`, `school` *, `direction`, `hire_date`, `photo`
- **Description :** Mettre à jour — membres du personnel. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/staff/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/staff/{id}/>
- **Résumé :** Supprimer — membres du personnel
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — membres du personnel. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Pièces justificatives

### `GET /api/attachments/`

- **URL de production :** <https://api.codegrowthalive.com/api/attachments/>
- **Résumé :** Lister — pièces justificatives
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string), `transaction` (requête, facultatif, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedAttachmentList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — pièces justificatives. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/attachments/`

- **URL de production :** <https://api.codegrowthalive.com/api/attachments/>
- **Résumé :** Créer — pièces justificatives
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Attachment` — `transaction` *, `file` *; `application/x-www-form-urlencoded` (obligatoire) : `Attachment` — `transaction` *, `file` *; `multipart/form-data` (obligatoire) : `Attachment` — `transaction` *, `file` *
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Attachment` — `id` *, `transaction` *, `file` *, `created_at` *, `updated_at` *
- **Description :** Créer — pièces justificatives. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/attachments/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/attachments/{id}/>
- **Résumé :** Consulter — pièces justificatives
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Attachment` — `id` *, `transaction` *, `file` *, `created_at` *, `updated_at` *
- **Description :** Consulter — pièces justificatives. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/attachments/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/attachments/{id}/>
- **Résumé :** Remplacer — pièces justificatives
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Attachment` — `transaction` *, `file` *; `application/x-www-form-urlencoded` (obligatoire) : `Attachment` — `transaction` *, `file` *; `multipart/form-data` (obligatoire) : `Attachment` — `transaction` *, `file` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Attachment` — `id` *, `transaction` *, `file` *, `created_at` *, `updated_at` *
- **Description :** Remplacer — pièces justificatives. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/attachments/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/attachments/{id}/>
- **Résumé :** Mettre à jour — pièces justificatives
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedAttachment` — `transaction`, `file`; `application/x-www-form-urlencoded` (facultatif) : `PatchedAttachment` — `transaction`, `file`; `multipart/form-data` (facultatif) : `PatchedAttachment` — `transaction`, `file`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Attachment` — `id` *, `transaction` *, `file` *, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — pièces justificatives. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/attachments/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/attachments/{id}/>
- **Résumé :** Supprimer — pièces justificatives
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — pièces justificatives. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Présences

### `GET /api/attendance/corrections/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/corrections/>
- **Résumé :** Lister — corrections de présence
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `line` (requête, facultatif, integer), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedAttendanceCorrectionList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — corrections de présence. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/attendance/corrections/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/corrections/>
- **Résumé :** Créer — corrections de présence
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `AttendanceCorrection` — `line` *, `new_status` *, `reason` *; `application/x-www-form-urlencoded` (obligatoire) : `AttendanceCorrection` — `line` *, `new_status` *, `reason` *; `multipart/form-data` (obligatoire) : `AttendanceCorrection` — `line` *, `new_status` *, `reason` *
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `AttendanceCorrection` — `id` *, `line` *, `old_status` *, `new_status` *, `reason` *, `corrected_by` *, `corrected_at` *
- **Description :** Créer — corrections de présence. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/attendance/corrections/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/corrections/{id}/>
- **Résumé :** Consulter — corrections de présence
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `AttendanceCorrection` — `id` *, `line` *, `old_status` *, `new_status` *, `reason` *, `corrected_by` *, `corrected_at` *
- **Description :** Consulter — corrections de présence. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/attendance/lines/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/lines/>
- **Résumé :** Lister — lignes de présence
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string), `session` (requête, facultatif, integer), `staff` (requête, facultatif, integer), `status` (requête, facultatif, valeurs : `ABSENT`, `LATE`, `PRESENT`)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedAttendanceLineList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — lignes de présence. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/attendance/lines/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/lines/>
- **Résumé :** Créer — lignes de présence
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `AttendanceLine` — `session` *, `staff` *, `status`, `arrival_time`, `reason`; `application/x-www-form-urlencoded` (obligatoire) : `AttendanceLine` — `session` *, `staff` *, `status`, `arrival_time`, `reason`; `multipart/form-data` (obligatoire) : `AttendanceLine` — `session` *, `staff` *, `status`, `arrival_time`, `reason`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `AttendanceLine` — `id` *, `session` *, `staff` *, `staff_name` *, `status`, `arrival_time`, `reason`
- **Description :** Créer — lignes de présence. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/attendance/lines/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/lines/{id}/>
- **Résumé :** Consulter — lignes de présence
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `AttendanceLine` — `id` *, `session` *, `staff` *, `staff_name` *, `status`, `arrival_time`, `reason`
- **Description :** Consulter — lignes de présence. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/attendance/lines/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/lines/{id}/>
- **Résumé :** Remplacer — lignes de présence
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `AttendanceLine` — `session` *, `staff` *, `status`, `arrival_time`, `reason`; `application/x-www-form-urlencoded` (obligatoire) : `AttendanceLine` — `session` *, `staff` *, `status`, `arrival_time`, `reason`; `multipart/form-data` (obligatoire) : `AttendanceLine` — `session` *, `staff` *, `status`, `arrival_time`, `reason`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `AttendanceLine` — `id` *, `session` *, `staff` *, `staff_name` *, `status`, `arrival_time`, `reason`
- **Description :** Remplacer — lignes de présence. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/attendance/lines/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/lines/{id}/>
- **Résumé :** Mettre à jour — lignes de présence
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedAttendanceLine` — `session`, `staff`, `status`, `arrival_time`, `reason`; `application/x-www-form-urlencoded` (facultatif) : `PatchedAttendanceLine` — `session`, `staff`, `status`, `arrival_time`, `reason`; `multipart/form-data` (facultatif) : `PatchedAttendanceLine` — `session`, `staff`, `status`, `arrival_time`, `reason`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `AttendanceLine` — `id` *, `session` *, `staff` *, `staff_name` *, `status`, `arrival_time`, `reason`
- **Description :** Mettre à jour — lignes de présence. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/attendance/lines/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/lines/{id}/>
- **Résumé :** Supprimer — lignes de présence
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — lignes de présence. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/attendance/reports/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/reports/>
- **Résumé :** Consulter les rapports de présence
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : Liste de `AttendancePeriodSheet` — `period` *, `start_date` *, `end_date` *, `staff` *
- **Description :** Produit un rapport agrégé par jour, semaine ou mois, avec les filtres de période, de personnel et de direction.

### `GET /api/attendance/sessions/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/sessions/>
- **Résumé :** Lister — Présences
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `date` (requête, facultatif, date), `direction` (requête, facultatif, integer), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string), `status` (requête, facultatif, valeurs : `OPEN`, `VALIDATED`)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedAttendanceSessionList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — Présences. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/attendance/sessions/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/sessions/>
- **Résumé :** Créer — Présences
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`; `application/x-www-form-urlencoded` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`; `multipart/form-data` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `AttendanceSession` — `id` *, `school` *, `direction` *, `school_year` *, `date`, `status` *, `opened_by` *, `validated_at` *, `validated_by` *, `holiday_override`, `lines` *, `created_at` *, `updated_at` *
- **Description :** Créer — Présences. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/attendance/sessions/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/sessions/{id}/>
- **Résumé :** Consulter — Présences
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `AttendanceSession` — `id` *, `school` *, `direction` *, `school_year` *, `date`, `status` *, `opened_by` *, `validated_at` *, `validated_by` *, `holiday_override`, `lines` *, `created_at` *, `updated_at` *
- **Description :** Consulter — Présences. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/attendance/sessions/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/sessions/{id}/>
- **Résumé :** Remplacer — Présences
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`; `application/x-www-form-urlencoded` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`; `multipart/form-data` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `AttendanceSession` — `id` *, `school` *, `direction` *, `school_year` *, `date`, `status` *, `opened_by` *, `validated_at` *, `validated_by` *, `holiday_override`, `lines` *, `created_at` *, `updated_at` *
- **Description :** Remplacer — Présences. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/attendance/sessions/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/sessions/{id}/>
- **Résumé :** Mettre à jour — Présences
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedAttendanceSession` — `school`, `direction`, `school_year`, `date`, `holiday_override`; `application/x-www-form-urlencoded` (facultatif) : `PatchedAttendanceSession` — `school`, `direction`, `school_year`, `date`, `holiday_override`; `multipart/form-data` (facultatif) : `PatchedAttendanceSession` — `school`, `direction`, `school_year`, `date`, `holiday_override`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `AttendanceSession` — `id` *, `school` *, `direction` *, `school_year` *, `date`, `status` *, `opened_by` *, `validated_at` *, `validated_by` *, `holiday_override`, `lines` *, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — Présences. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/attendance/sessions/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/sessions/{id}/>
- **Résumé :** Supprimer — Présences
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — Présences. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/attendance/sessions/{id}/mark-all-present/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/sessions/{id}/mark-all-present/>
- **Résumé :** Marquer tous les élèves présents
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`; `application/x-www-form-urlencoded` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`; `multipart/form-data` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `AttendanceSession` — `id` *, `school` *, `direction` *, `school_year` *, `date`, `status` *, `opened_by` *, `validated_at` *, `validated_by` *, `holiday_override`, `lines` *, `created_at` *, `updated_at` *
- **Description :** Marque comme présents les élèves de la séance ciblée, sous réserve des règles de verrouillage et de rôle.

### `POST /api/attendance/sessions/{id}/unlock/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/sessions/{id}/unlock/>
- **Résumé :** Déverrouiller une séance de présence
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`; `application/x-www-form-urlencoded` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`; `multipart/form-data` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `AttendanceSession` — `id` *, `school` *, `direction` *, `school_year` *, `date`, `status` *, `opened_by` *, `validated_at` *, `validated_by` *, `holiday_override`, `lines` *, `created_at` *, `updated_at` *
- **Description :** Déverrouille la séance ciblée selon les permissions métier.

### `POST /api/attendance/sessions/{id}/validate/`

- **URL de production :** <https://api.codegrowthalive.com/api/attendance/sessions/{id}/validate/>
- **Résumé :** Valider une séance de présence
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`; `application/x-www-form-urlencoded` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`; `multipart/form-data` (obligatoire) : `AttendanceSession` — `school` *, `direction` *, `school_year` *, `date`, `holiday_override`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `AttendanceSession` — `id` *, `school` *, `direction` *, `school_year` *, `date`, `status` *, `opened_by` *, `validated_at` *, `validated_by` *, `holiday_override`, `lines` *, `created_at` *, `updated_at` *
- **Description :** Valide et verrouille la séance ciblée selon les permissions métier.

## Rapports financiers

### `GET /api/finance/revenue-allocation/`

- **URL de production :** <https://api.codegrowthalive.com/api/finance/revenue-allocation/>
- **Résumé :** Consulter le rapport de répartition des recettes
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Renvoie les montants collectés, affectés, dépensés et disponibles ainsi que les indicateurs de rapprochement.

## Règles d'affectation

### `GET /api/allocation-rules/`

- **URL de production :** <https://api.codegrowthalive.com/api/allocation-rules/>
- **Résumé :** Lister — règles d'affectation
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `code` (requête, facultatif, string), `is_active` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string), `source_type` (requête, facultatif, valeurs : `BANK_DEPOSIT`, `EXPENSE`, `OTHER_INCOME`, `SALARY_ADVANCE`, `SALARY_PAYMENT`, `STUDENT_PAYMENT`)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedAllocationRuleList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — règles d'affectation. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/allocation-rules/`

- **URL de production :** <https://api.codegrowthalive.com/api/allocation-rules/>
- **Résumé :** Créer — règles d'affectation
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `AllocationRule` — `school` *, `code` *, `label` *, `source_type`, `cash_box`, `is_active`, `lines` *; `application/x-www-form-urlencoded` (obligatoire) : `AllocationRule` — `school` *, `code` *, `label` *, `source_type`, `cash_box`, `is_active`, `lines` *; `multipart/form-data` (obligatoire) : `AllocationRule` — `school` *, `code` *, `label` *, `source_type`, `cash_box`, `is_active`, `lines` *
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `AllocationRule` — `id` *, `school` *, `code` *, `label` *, `source_type`, `cash_box`, `is_active`, `lines` *, `created_at` *, `updated_at` *
- **Description :** Créer — règles d'affectation. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/allocation-rules/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/allocation-rules/{id}/>
- **Résumé :** Consulter — règles d'affectation
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `AllocationRule` — `id` *, `school` *, `code` *, `label` *, `source_type`, `cash_box`, `is_active`, `lines` *, `created_at` *, `updated_at` *
- **Description :** Consulter — règles d'affectation. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/allocation-rules/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/allocation-rules/{id}/>
- **Résumé :** Remplacer — règles d'affectation
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `AllocationRule` — `school` *, `code` *, `label` *, `source_type`, `cash_box`, `is_active`, `lines` *; `application/x-www-form-urlencoded` (obligatoire) : `AllocationRule` — `school` *, `code` *, `label` *, `source_type`, `cash_box`, `is_active`, `lines` *; `multipart/form-data` (obligatoire) : `AllocationRule` — `school` *, `code` *, `label` *, `source_type`, `cash_box`, `is_active`, `lines` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `AllocationRule` — `id` *, `school` *, `code` *, `label` *, `source_type`, `cash_box`, `is_active`, `lines` *, `created_at` *, `updated_at` *
- **Description :** Remplacer — règles d'affectation. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/allocation-rules/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/allocation-rules/{id}/>
- **Résumé :** Mettre à jour — règles d'affectation
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedAllocationRule` — `school`, `code`, `label`, `source_type`, `cash_box`, `is_active`, `lines`; `application/x-www-form-urlencoded` (facultatif) : `PatchedAllocationRule` — `school`, `code`, `label`, `source_type`, `cash_box`, `is_active`, `lines`; `multipart/form-data` (facultatif) : `PatchedAllocationRule` — `school`, `code`, `label`, `source_type`, `cash_box`, `is_active`, `lines`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `AllocationRule` — `id` *, `school` *, `code` *, `label` *, `source_type`, `cash_box`, `is_active`, `lines` *, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — règles d'affectation. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/allocation-rules/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/allocation-rules/{id}/>
- **Résumé :** Supprimer — règles d'affectation
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — règles d'affectation. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Rubriques de frais

### `GET /api/fee-items/`

- **URL de production :** <https://api.codegrowthalive.com/api/fee-items/>
- **Résumé :** Lister — rubriques de frais
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `direction` (requête, facultatif, integer), `is_active` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedFeeItemList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — rubriques de frais. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/fee-items/`

- **URL de production :** <https://api.codegrowthalive.com/api/fee-items/>
- **Résumé :** Créer — rubriques de frais
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `FeeItem` — `school` *, `label` *, `direction`, `classes`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `FeeItem` — `school` *, `label` *, `direction`, `classes`, `is_active`; `multipart/form-data` (obligatoire) : `FeeItem` — `school` *, `label` *, `direction`, `classes`, `is_active`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `FeeItem` — `id` *, `school` *, `label` *, `direction`, `direction_name` *, `classes`, `scope` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Créer — rubriques de frais. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/fee-items/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/fee-items/{id}/>
- **Résumé :** Consulter — rubriques de frais
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `FeeItem` — `id` *, `school` *, `label` *, `direction`, `direction_name` *, `classes`, `scope` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Consulter — rubriques de frais. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/fee-items/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/fee-items/{id}/>
- **Résumé :** Remplacer — rubriques de frais
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `FeeItem` — `school` *, `label` *, `direction`, `classes`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `FeeItem` — `school` *, `label` *, `direction`, `classes`, `is_active`; `multipart/form-data` (obligatoire) : `FeeItem` — `school` *, `label` *, `direction`, `classes`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `FeeItem` — `id` *, `school` *, `label` *, `direction`, `direction_name` *, `classes`, `scope` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Remplacer — rubriques de frais. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/fee-items/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/fee-items/{id}/>
- **Résumé :** Mettre à jour — rubriques de frais
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedFeeItem` — `school`, `label`, `direction`, `classes`, `is_active`; `application/x-www-form-urlencoded` (facultatif) : `PatchedFeeItem` — `school`, `label`, `direction`, `classes`, `is_active`; `multipart/form-data` (facultatif) : `PatchedFeeItem` — `school`, `label`, `direction`, `classes`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `FeeItem` — `id` *, `school` *, `label` *, `direction`, `direction_name` *, `classes`, `scope` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — rubriques de frais. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/fee-items/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/fee-items/{id}/>
- **Résumé :** Supprimer — rubriques de frais
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — rubriques de frais. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/fee-items/{id}/configure-scales/`

- **URL de production :** <https://api.codegrowthalive.com/api/fee-items/{id}/configure-scales/>
- **Résumé :** Configurer les barèmes d'une rubrique
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer), `direction` (requête, facultatif, integer), `is_active` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** `application/json` (obligatoire) : `FeeConfigure` — `school_year` *, `amount` *, `currency` *, `classes`; `application/x-www-form-urlencoded` (obligatoire) : `FeeConfigure` — `school_year` *, `amount` *, `currency` *, `classes`; `multipart/form-data` (obligatoire) : `FeeConfigure` — `school_year` *, `amount` *, `currency` *, `classes`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedFeeScaleList` — `count` *, `next`, `previous`, `results` *
- **Description :** Applique un même montant aux classes visées par la rubrique et génère les dettes des élèves inscrits.

## Synchronisation

### `GET /api/sync/batches/`

- **URL de production :** <https://api.codegrowthalive.com/api/sync/batches/>
- **Résumé :** Lister — lots de synchronisation
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : Liste de `SyncBatch` — `id` *, `batch_id` *, `status` *, `summary`, `created_at` *, `records` *
- **Description :** Lister — lots de synchronisation. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/sync/changes/`

- **URL de production :** <https://api.codegrowthalive.com/api/sync/changes/>
- **Résumé :** Lister — Synchronisation
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SyncChangesResponse` — `changes` *, `next_cursor` *, `has_more` *
- **Description :** Lister — Synchronisation. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/sync/devices/`

- **URL de production :** <https://api.codegrowthalive.com/api/sync/devices/>
- **Résumé :** Lister — appareils de synchronisation
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : Liste de `SyncDevice` — `id` *, `device_id` *, `label` *, `user` *, `last_seen_at` *
- **Description :** Lister — appareils de synchronisation. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/sync/devices/`

- **URL de production :** <https://api.codegrowthalive.com/api/sync/devices/>
- **Résumé :** Créer — appareils de synchronisation
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `SyncDevice` — `label` *; `application/x-www-form-urlencoded` (obligatoire) : `SyncDevice` — `label` *; `multipart/form-data` (obligatoire) : `SyncDevice` — `label` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SyncDevice` — `id` *, `device_id` *, `label` *, `user` *, `last_seen_at` *
- **Description :** Créer — appareils de synchronisation. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/sync/status/`

- **URL de production :** <https://api.codegrowthalive.com/api/sync/status/>
- **Résumé :** Lister — Synchronisation
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SyncStatusResponse` — `school` *, `last_change_id` *, `pending_changes` *, `devices` *
- **Description :** Lister — Synchronisation. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/sync/upload/`

- **URL de production :** <https://api.codegrowthalive.com/api/sync/upload/>
- **Résumé :** Créer — Synchronisation
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `SyncBatchInput` — `batch_id` *, `device_id`, `changes` *; `application/x-www-form-urlencoded` (obligatoire) : `SyncBatchInput` — `batch_id` *, `device_id`, `changes` *; `multipart/form-data` (obligatoire) : `SyncBatchInput` — `batch_id` *, `device_id`, `changes` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SyncBatch` — `id` *, `batch_id` *, `status` *, `summary`, `created_at` *, `records` *
- **Description :** Créer — Synchronisation. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Tableaux de bord

### `GET /api/dashboard/super-admin/`

- **URL de production :** <https://api.codegrowthalive.com/api/dashboard/super-admin/>
- **Résumé :** Lister — Tableaux de bord
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Lister — Tableaux de bord. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/dashboard/super-admin/activity/`

- **URL de production :** <https://api.codegrowthalive.com/api/dashboard/super-admin/activity/>
- **Résumé :** Consulter l'activité de la plateforme
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Consulter l'activité de la plateforme. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/dashboard/super-admin/overview/`

- **URL de production :** <https://api.codegrowthalive.com/api/dashboard/super-admin/overview/>
- **Résumé :** Lister — Tableaux de bord
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Lister — Tableaux de bord. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/dashboard/super-admin/schools/`

- **URL de production :** <https://api.codegrowthalive.com/api/dashboard/super-admin/schools/>
- **Résumé :** Lister — établissements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Lister — établissements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/dashboard/super-admin/subscriptions/`

- **URL de production :** <https://api.codegrowthalive.com/api/dashboard/super-admin/subscriptions/>
- **Résumé :** Lister — abonnements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Lister — abonnements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/dashboard/super-admin/users/`

- **URL de production :** <https://api.codegrowthalive.com/api/dashboard/super-admin/users/>
- **Résumé :** Lister — utilisateurs
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Lister — utilisateurs. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Taux de change

### `GET /api/exchange-rates/`

- **URL de production :** <https://api.codegrowthalive.com/api/exchange-rates/>
- **Résumé :** Lister — taux de change
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `date` (requête, facultatif, date), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string), `source_currency` (requête, facultatif, valeurs : `CDF`, `USD`), `target_currency` (requête, facultatif, valeurs : `CDF`, `USD`)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedExchangeRateList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — taux de change. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/exchange-rates/`

- **URL de production :** <https://api.codegrowthalive.com/api/exchange-rates/>
- **Résumé :** Créer — taux de change
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `ExchangeRate` — `school` *, `date` *, `source_currency` *, `target_currency` *, `rate` *; `application/x-www-form-urlencoded` (obligatoire) : `ExchangeRate` — `school` *, `date` *, `source_currency` *, `target_currency` *, `rate` *; `multipart/form-data` (obligatoire) : `ExchangeRate` — `school` *, `date` *, `source_currency` *, `target_currency` *, `rate` *
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `ExchangeRate` — `id` *, `school` *, `date` *, `source_currency` *, `target_currency` *, `rate` *, `set_by` *
- **Description :** Créer — taux de change. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/exchange-rates/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/exchange-rates/{id}/>
- **Résumé :** Consulter — taux de change
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ExchangeRate` — `id` *, `school` *, `date` *, `source_currency` *, `target_currency` *, `rate` *, `set_by` *
- **Description :** Consulter — taux de change. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/exchange-rates/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/exchange-rates/{id}/>
- **Résumé :** Remplacer — taux de change
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `ExchangeRate` — `school` *, `date` *, `source_currency` *, `target_currency` *, `rate` *; `application/x-www-form-urlencoded` (obligatoire) : `ExchangeRate` — `school` *, `date` *, `source_currency` *, `target_currency` *, `rate` *; `multipart/form-data` (obligatoire) : `ExchangeRate` — `school` *, `date` *, `source_currency` *, `target_currency` *, `rate` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ExchangeRate` — `id` *, `school` *, `date` *, `source_currency` *, `target_currency` *, `rate` *, `set_by` *
- **Description :** Remplacer — taux de change. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/exchange-rates/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/exchange-rates/{id}/>
- **Résumé :** Mettre à jour — taux de change
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedExchangeRate` — `school`, `date`, `source_currency`, `target_currency`, `rate`; `application/x-www-form-urlencoded` (facultatif) : `PatchedExchangeRate` — `school`, `date`, `source_currency`, `target_currency`, `rate`; `multipart/form-data` (facultatif) : `PatchedExchangeRate` — `school`, `date`, `source_currency`, `target_currency`, `rate`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ExchangeRate` — `id` *, `school` *, `date` *, `source_currency` *, `target_currency` *, `rate` *, `set_by` *
- **Description :** Mettre à jour — taux de change. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/exchange-rates/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/exchange-rates/{id}/>
- **Résumé :** Supprimer — taux de change
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — taux de change. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/exchange-rates/current/`

- **URL de production :** <https://api.codegrowthalive.com/api/exchange-rates/current/>
- **Résumé :** Consulter le taux de change en vigueur
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `ExchangeRate` — `id` *, `school` *, `date` *, `source_currency` *, `target_currency` *, `rate` *, `set_by` *
- **Description :** Renvoie le taux de change le plus récent de l'établissement.

## Transactions

### `GET /api/transactions/`

- **URL de production :** <https://api.codegrowthalive.com/api/transactions/>
- **Résumé :** Lister — transactions
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `allocation_bucket` (requête, facultatif, valeurs : `OPERATIONS`, `PERSONNEL`), `cash_box` (requête, facultatif, integer), `currency` (requête, facultatif, valeurs : `CDF`, `USD`), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string), `status` (requête, facultatif, valeurs : `APPROVED`, `PENDING_APPROVAL`, `POSTED`, `REJECTED`, `REVERSED`), `student` (requête, facultatif, integer), `type` (requête, facultatif, valeurs : `BANK_DEPOSIT`, `EXPENSE`, `OTHER_INCOME`, `SALARY_ADVANCE`, `SALARY_PAYMENT`, `STUDENT_PAYMENT`)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedTransactionList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — transactions. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/transactions/`

- **URL de production :** <https://api.codegrowthalive.com/api/transactions/>
- **Résumé :** Créer — transactions
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Transaction` — `school` *, `cash_box` *, `type` *, `date`, `amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `idempotency_key`; `application/x-www-form-urlencoded` (obligatoire) : `Transaction` — `school` *, `cash_box` *, `type` *, `date`, `amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `idempotency_key`; `multipart/form-data` (obligatoire) : `Transaction` — `school` *, `cash_box` *, `type` *, `date`, `amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `idempotency_key`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Transaction` — `id` *, `school` *, `cash_box` *, `type` *, `type_display` *, `flow` *, `number` *, `date`, `amount` *, `signed_amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `status` *, `status_display` *, `reversal_of` *, `idempotency_key`, `approved_by` *, `disbursed_by` *, `disbursed_at` *, `posted_at` *, `created_at` *, `updated_at` *
- **Description :** Créer — transactions. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/transactions/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/transactions/{id}/>
- **Résumé :** Consulter — transactions
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Transaction` — `id` *, `school` *, `cash_box` *, `type` *, `type_display` *, `flow` *, `number` *, `date`, `amount` *, `signed_amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `status` *, `status_display` *, `reversal_of` *, `idempotency_key`, `approved_by` *, `disbursed_by` *, `disbursed_at` *, `posted_at` *, `created_at` *, `updated_at` *
- **Description :** Consulter — transactions. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/transactions/{id}/approve/`

- **URL de production :** <https://api.codegrowthalive.com/api/transactions/{id}/approve/>
- **Résumé :** Valider une sortie (promoteur)
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Transaction` — `school` *, `cash_box` *, `type` *, `date`, `amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `idempotency_key`; `application/x-www-form-urlencoded` (obligatoire) : `Transaction` — `school` *, `cash_box` *, `type` *, `date`, `amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `idempotency_key`; `multipart/form-data` (obligatoire) : `Transaction` — `school` *, `cash_box` *, `type` *, `date`, `amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `idempotency_key`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Transaction` — `id` *, `school` *, `cash_box` *, `type` *, `type_display` *, `flow` *, `number` *, `date`, `amount` *, `signed_amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `status` *, `status_display` *, `reversal_of` *, `idempotency_key`, `approved_by` *, `disbursed_by` *, `disbursed_at` *, `posted_at` *, `created_at` *, `updated_at` *
- **Description :** Valide une sortie en attente : elle passe à « Approuvé — à décaisser » et attend la sortie d'argent par le percepteur. Une entrée en attente (synchronisation) est comptabilisée.

### `POST /api/transactions/{id}/disburse/`

- **URL de production :** <https://api.codegrowthalive.com/api/transactions/{id}/disburse/>
- **Résumé :** Décaisser une sortie validée (percepteur)
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `Disburse` — `reference`, `counterparty`; `application/x-www-form-urlencoded` (facultatif) : `Disburse` — `reference`, `counterparty`; `multipart/form-data` (facultatif) : `Disburse` — `reference`, `counterparty`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Transaction` — `id` *, `school` *, `cash_box` *, `type` *, `type_display` *, `flow` *, `number` *, `date`, `amount` *, `signed_amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `status` *, `status_display` *, `reversal_of` *, `idempotency_key`, `approved_by` *, `disbursed_by` *, `disbursed_at` *, `posted_at` *, `created_at` *, `updated_at` *
- **Description :** Effectue la sortie d'argent d'une dépense validée par le promoteur, sur la caisse du percepteur, dans la limite du solde en espèces. La transaction est alors comptabilisée.

### `POST /api/transactions/{id}/reject/`

- **URL de production :** <https://api.codegrowthalive.com/api/transactions/{id}/reject/>
- **Résumé :** Rejeter une transaction
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Transaction` — `school` *, `cash_box` *, `type` *, `date`, `amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `idempotency_key`; `application/x-www-form-urlencoded` (obligatoire) : `Transaction` — `school` *, `cash_box` *, `type` *, `date`, `amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `idempotency_key`; `multipart/form-data` (obligatoire) : `Transaction` — `school` *, `cash_box` *, `type` *, `date`, `amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `idempotency_key`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Transaction` — `id` *, `school` *, `cash_box` *, `type` *, `type_display` *, `flow` *, `number` *, `date`, `amount` *, `signed_amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `status` *, `status_display` *, `reversal_of` *, `idempotency_key`, `approved_by` *, `disbursed_by` *, `disbursed_at` *, `posted_at` *, `created_at` *, `updated_at` *
- **Description :** Rejette une sortie non encore décaissée (en attente ou validée) avec un motif obligatoire.

### `POST /api/transactions/{id}/reverse/`

- **URL de production :** <https://api.codegrowthalive.com/api/transactions/{id}/reverse/>
- **Résumé :** Extourner une transaction
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Transaction` — `school` *, `cash_box` *, `type` *, `date`, `amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `idempotency_key`; `application/x-www-form-urlencoded` (obligatoire) : `Transaction` — `school` *, `cash_box` *, `type` *, `date`, `amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `idempotency_key`; `multipart/form-data` (obligatoire) : `Transaction` — `school` *, `cash_box` *, `type` *, `date`, `amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `idempotency_key`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Transaction` — `id` *, `school` *, `cash_box` *, `type` *, `type_display` *, `flow` *, `number` *, `date`, `amount` *, `signed_amount` *, `currency` *, `exchange_rate`, `method`, `reference`, `reason`, `counterparty`, `student`, `fee_item`, `category`, `payroll_ref`, `allocation_bucket`, `status` *, `status_display` *, `reversal_of` *, `idempotency_key`, `approved_by` *, `disbursed_by` *, `disbursed_at` *, `posted_at` *, `created_at` *, `updated_at` *
- **Description :** Crée une écriture inverse liée à l'originale et requiert un motif.

### `GET /api/transactions/summary/`

- **URL de production :** <https://api.codegrowthalive.com/api/transactions/summary/>
- **Résumé :** Consulter le résumé des entrées et sorties
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Totalise les entrées et les sorties visibles par devise.

## Types d'utilisateurs

### `GET /api/roles/`

- **URL de production :** <https://api.codegrowthalive.com/api/roles/>
- **Résumé :** Lister — types d'utilisateurs
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `is_active` (requête, facultatif, boolean), `is_system` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedRoleDefinitionList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — types d'utilisateurs. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/roles/`

- **URL de production :** <https://api.codegrowthalive.com/api/roles/>
- **Résumé :** Créer — types d'utilisateurs
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `RoleDefinition` — `code` *, `name` *, `description`, `permissions`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `RoleDefinition` — `code` *, `name` *, `description`, `permissions`, `is_active`; `multipart/form-data` (obligatoire) : `RoleDefinition` — `code` *, `name` *, `description`, `permissions`, `is_active`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `RoleDefinition` — `id` *, `code` *, `name` *, `description`, `permissions`, `is_system` *, `is_active`, `users_count` *, `created_at` *, `updated_at` *
- **Description :** Créer — types d'utilisateurs. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/roles/{code}/`

- **URL de production :** <https://api.codegrowthalive.com/api/roles/{code}/>
- **Résumé :** Consulter — types d'utilisateurs
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `code` (chemin, obligatoire, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `RoleDefinition` — `id` *, `code` *, `name` *, `description`, `permissions`, `is_system` *, `is_active`, `users_count` *, `created_at` *, `updated_at` *
- **Description :** Consulter — types d'utilisateurs. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/roles/{code}/`

- **URL de production :** <https://api.codegrowthalive.com/api/roles/{code}/>
- **Résumé :** Remplacer — types d'utilisateurs
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `code` (chemin, obligatoire, string)
- **Corps :** `application/json` (obligatoire) : `RoleDefinition` — `code` *, `name` *, `description`, `permissions`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `RoleDefinition` — `code` *, `name` *, `description`, `permissions`, `is_active`; `multipart/form-data` (obligatoire) : `RoleDefinition` — `code` *, `name` *, `description`, `permissions`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `RoleDefinition` — `id` *, `code` *, `name` *, `description`, `permissions`, `is_system` *, `is_active`, `users_count` *, `created_at` *, `updated_at` *
- **Description :** Remplacer — types d'utilisateurs. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/roles/{code}/`

- **URL de production :** <https://api.codegrowthalive.com/api/roles/{code}/>
- **Résumé :** Mettre à jour — types d'utilisateurs
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `code` (chemin, obligatoire, string)
- **Corps :** `application/json` (facultatif) : `PatchedRoleDefinition` — `code`, `name`, `description`, `permissions`, `is_active`; `application/x-www-form-urlencoded` (facultatif) : `PatchedRoleDefinition` — `code`, `name`, `description`, `permissions`, `is_active`; `multipart/form-data` (facultatif) : `PatchedRoleDefinition` — `code`, `name`, `description`, `permissions`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `RoleDefinition` — `id` *, `code` *, `name` *, `description`, `permissions`, `is_system` *, `is_active`, `users_count` *, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — types d'utilisateurs. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/roles/{code}/`

- **URL de production :** <https://api.codegrowthalive.com/api/roles/{code}/>
- **Résumé :** Supprimer — types d'utilisateurs
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `code` (chemin, obligatoire, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — types d'utilisateurs. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/roles/{code}/reset/`

- **URL de production :** <https://api.codegrowthalive.com/api/roles/{code}/reset/>
- **Résumé :** Rétablir les permissions d'un rôle système
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `code` (chemin, obligatoire, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `RoleDefinition` — `id` *, `code` *, `name` *, `description`, `permissions`, `is_system` *, `is_active`, `users_count` *, `created_at` *, `updated_at` *
- **Description :** Rétablit les permissions par défaut d'un rôle système.

## Utilisateurs

### `GET /api/users/`

- **URL de production :** <https://api.codegrowthalive.com/api/users/>
- **Résumé :** Lister — utilisateurs
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `is_active` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `role` (requête, facultatif, string), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedUserList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — utilisateurs. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/users/`

- **URL de production :** <https://api.codegrowthalive.com/api/users/>
- **Résumé :** Créer — utilisateurs
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `UserCreate` — `username` *, `email` *, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `password`, `school`, `direction`, `cash_box`; `application/x-www-form-urlencoded` (obligatoire) : `UserCreate` — `username` *, `email` *, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `password`, `school`, `direction`, `cash_box`; `multipart/form-data` (obligatoire) : `UserCreate` — `username` *, `email` *, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `password`, `school`, `direction`, `cash_box`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `UserCreate` — `id` *, `username` *, `email` *, `first_name`, `last_name`, `role`, `role_display` *, `phone`, `sexe`, `address`, `is_active`, `must_change_password` *, `last_login` *, `date_joined` *, `schools` *, `initial_password` *
- **Description :** Créer — utilisateurs. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/users/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/users/{id}/>
- **Résumé :** Consulter — utilisateurs
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `User` — `id` *, `username` *, `email` *, `first_name`, `last_name`, `role`, `role_display` *, `phone`, `sexe`, `address`, `is_active`, `must_change_password` *, `last_login` *, `date_joined` *, `schools` *
- **Description :** Consulter — utilisateurs. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/users/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/users/{id}/>
- **Résumé :** Remplacer — utilisateurs
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `User` — `username` *, `email` *, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `password`; `application/x-www-form-urlencoded` (obligatoire) : `User` — `username` *, `email` *, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `password`; `multipart/form-data` (obligatoire) : `User` — `username` *, `email` *, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `password`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `User` — `id` *, `username` *, `email` *, `first_name`, `last_name`, `role`, `role_display` *, `phone`, `sexe`, `address`, `is_active`, `must_change_password` *, `last_login` *, `date_joined` *, `schools` *
- **Description :** Remplacer — utilisateurs. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/users/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/users/{id}/>
- **Résumé :** Mettre à jour — utilisateurs
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedUser` — `username`, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `password`; `application/x-www-form-urlencoded` (facultatif) : `PatchedUser` — `username`, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `password`; `multipart/form-data` (facultatif) : `PatchedUser` — `username`, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `password`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `User` — `id` *, `username` *, `email` *, `first_name`, `last_name`, `role`, `role_display` *, `phone`, `sexe`, `address`, `is_active`, `must_change_password` *, `last_login` *, `date_joined` *, `schools` *
- **Description :** Mettre à jour — utilisateurs. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/users/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/users/{id}/>
- **Résumé :** Supprimer — utilisateurs
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — utilisateurs. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/users/{id}/activate/`

- **URL de production :** <https://api.codegrowthalive.com/api/users/{id}/activate/>
- **Résumé :** Activer un compte utilisateur
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `User` — `id` *, `username` *, `email` *, `first_name`, `last_name`, `role`, `role_display` *, `phone`, `sexe`, `address`, `is_active`, `must_change_password` *, `last_login` *, `date_joined` *, `schools` *
- **Description :** Réactive un compte utilisateur désactivé.

### `POST /api/users/{id}/approve/`

- **URL de production :** <https://api.codegrowthalive.com/api/users/{id}/approve/>
- **Résumé :** Approuver une inscription
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `UserApprove` — `role`, `school`, `direction`, `cash_box`, `reset_password`; `application/x-www-form-urlencoded` (facultatif) : `UserApprove` — `role`, `school`, `direction`, `cash_box`, `reset_password`; `multipart/form-data` (facultatif) : `UserApprove` — `role`, `school`, `direction`, `cash_box`, `reset_password`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Active un compte auto-inscrit, lui attribue un rôle et l'affecte à un établissement.

### `POST /api/users/{id}/deactivate/`

- **URL de production :** <https://api.codegrowthalive.com/api/users/{id}/deactivate/>
- **Résumé :** Désactiver un compte utilisateur
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `User` — `id` *, `username` *, `email` *, `first_name`, `last_name`, `role`, `role_display` *, `phone`, `sexe`, `address`, `is_active`, `must_change_password` *, `last_login` *, `date_joined` *, `schools` *
- **Description :** Désactive un compte utilisateur sans le supprimer.

### `POST /api/users/{id}/reset-password/`

- **URL de production :** <https://api.codegrowthalive.com/api/users/{id}/reset-password/>
- **Résumé :** Réinitialiser le mot de passe d'un utilisateur
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `AdminResetPassword` — `new_password`; `application/x-www-form-urlencoded` (facultatif) : `AdminResetPassword` — `new_password`; `multipart/form-data` (facultatif) : `AdminResetPassword` — `new_password`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Réinitialise le mot de passe (valeur fournie ou mot de passe par défaut) et impose son changement à la prochaine connexion.

### `GET /api/users/pending/`

- **URL de production :** <https://api.codegrowthalive.com/api/users/pending/>
- **Résumé :** Lister les inscriptions en attente
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `is_active` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `role` (requête, facultatif, string), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedUserList` — `count` *, `next`, `previous`, `results` *
- **Description :** Renvoie les comptes auto-inscrits qui attendent l'activation par un administrateur.

## Échéances

### `GET /api/installments/`

- **URL de production :** <https://api.codegrowthalive.com/api/installments/>
- **Résumé :** Lister — échéances
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `fee_scale` (requête, facultatif, integer), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `rank` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedInstallmentList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — échéances. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/installments/`

- **URL de production :** <https://api.codegrowthalive.com/api/installments/>
- **Résumé :** Créer — échéances
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Installment` — `fee_scale` *, `rank` *, `due_date` *, `amount` *; `application/x-www-form-urlencoded` (obligatoire) : `Installment` — `fee_scale` *, `rank` *, `due_date` *, `amount` *; `multipart/form-data` (obligatoire) : `Installment` — `fee_scale` *, `rank` *, `due_date` *, `amount` *
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Installment` — `id` *, `fee_scale` *, `rank` *, `due_date` *, `amount` *
- **Description :** Créer — échéances. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/installments/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/installments/{id}/>
- **Résumé :** Consulter — échéances
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Installment` — `id` *, `fee_scale` *, `rank` *, `due_date` *, `amount` *
- **Description :** Consulter — échéances. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/installments/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/installments/{id}/>
- **Résumé :** Remplacer — échéances
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Installment` — `fee_scale` *, `rank` *, `due_date` *, `amount` *; `application/x-www-form-urlencoded` (obligatoire) : `Installment` — `fee_scale` *, `rank` *, `due_date` *, `amount` *; `multipart/form-data` (obligatoire) : `Installment` — `fee_scale` *, `rank` *, `due_date` *, `amount` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Installment` — `id` *, `fee_scale` *, `rank` *, `due_date` *, `amount` *
- **Description :** Remplacer — échéances. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/installments/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/installments/{id}/>
- **Résumé :** Mettre à jour — échéances
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedInstallment` — `fee_scale`, `rank`, `due_date`, `amount`; `application/x-www-form-urlencoded` (facultatif) : `PatchedInstallment` — `fee_scale`, `rank`, `due_date`, `amount`; `multipart/form-data` (facultatif) : `PatchedInstallment` — `fee_scale`, `rank`, `due_date`, `amount`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Installment` — `id` *, `fee_scale` *, `rank` *, `due_date` *, `amount` *
- **Description :** Mettre à jour — échéances. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/installments/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/installments/{id}/>
- **Résumé :** Supprimer — échéances
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — échéances. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

## Élèves

### `GET /api/students/`

- **URL de production :** <https://api.codegrowthalive.com/api/students/>
- **Résumé :** Lister — élèves
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `is_active` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `school` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedStudentList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — élèves. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/students/`

- **URL de production :** <https://api.codegrowthalive.com/api/students/>
- **Résumé :** Créer — élèves
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `Student` — `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `school` *, `birth_date`, `photo`, `guardian_name`, `guardian_phone`, `password`; `application/x-www-form-urlencoded` (obligatoire) : `Student` — `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `school` *, `birth_date`, `photo`, `guardian_name`, `guardian_phone`, `password`; `multipart/form-data` (obligatoire) : `Student` — `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `school` *, `birth_date`, `photo`, `guardian_name`, `guardian_phone`, `password`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `Student` — `id` *, `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `matricule` *, `school` *, `birth_date`, `photo`, `guardian_name`, `guardian_phone`
- **Description :** Créer — élèves. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/students/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/students/{id}/>
- **Résumé :** Consulter — élèves
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Student` — `id` *, `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `matricule` *, `school` *, `birth_date`, `photo`, `guardian_name`, `guardian_phone`
- **Description :** Consulter — élèves. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/students/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/students/{id}/>
- **Résumé :** Remplacer — élèves
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `Student` — `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `school` *, `birth_date`, `photo`, `guardian_name`, `guardian_phone`, `password`; `application/x-www-form-urlencoded` (obligatoire) : `Student` — `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `school` *, `birth_date`, `photo`, `guardian_name`, `guardian_phone`, `password`; `multipart/form-data` (obligatoire) : `Student` — `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `school` *, `birth_date`, `photo`, `guardian_name`, `guardian_phone`, `password`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Student` — `id` *, `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `matricule` *, `school` *, `birth_date`, `photo`, `guardian_name`, `guardian_phone`
- **Description :** Remplacer — élèves. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/students/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/students/{id}/>
- **Résumé :** Mettre à jour — élèves
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedStudent` — `username`, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `school`, `birth_date`, `photo`, `guardian_name`, `guardian_phone`, `password`; `application/x-www-form-urlencoded` (facultatif) : `PatchedStudent` — `username`, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `school`, `birth_date`, `photo`, `guardian_name`, `guardian_phone`, `password`; `multipart/form-data` (facultatif) : `PatchedStudent` — `username`, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `school`, `birth_date`, `photo`, `guardian_name`, `guardian_phone`, `password`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `Student` — `id` *, `username` *, `email`, `first_name`, `last_name`, `role`, `phone`, `sexe`, `address`, `is_active`, `matricule` *, `school` *, `birth_date`, `photo`, `guardian_name`, `guardian_phone`
- **Description :** Mettre à jour — élèves. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/students/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/students/{id}/>
- **Résumé :** Supprimer — élèves
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — élèves. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/students/{id}/record/`

- **URL de production :** <https://api.codegrowthalive.com/api/students/{id}/record/>
- **Résumé :** Consulter le dossier d'un élève
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : object
- **Description :** Renvoie l'identité, l'historique des classes et, selon les permissions, la situation financière.

## Établissements

### `GET /api/schools/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/>
- **Résumé :** Lister — établissements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `is_active` (requête, facultatif, boolean), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedSchoolList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — établissements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/schools/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/>
- **Résumé :** Créer — établissements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** Aucun paramètre déclaré.
- **Corps :** `application/json` (obligatoire) : `School` — `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `School` — `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `is_active`; `multipart/form-data` (obligatoire) : `School` — `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `is_active`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `School` — `id` *, `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `owner_name` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Créer — établissements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/schools/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{id}/>
- **Résumé :** Consulter — établissements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `School` — `id` *, `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `owner_name` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Consulter — établissements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PUT /api/schools/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{id}/>
- **Résumé :** Remplacer — établissements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `School` — `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `School` — `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `is_active`; `multipart/form-data` (obligatoire) : `School` — `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `School` — `id` *, `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `owner_name` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Remplacer — établissements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/schools/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{id}/>
- **Résumé :** Mettre à jour — établissements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedSchool` — `name`, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `is_active`; `application/x-www-form-urlencoded` (facultatif) : `PatchedSchool` — `name`, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `is_active`; `multipart/form-data` (facultatif) : `PatchedSchool` — `name`, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `School` — `id` *, `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `owner_name` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Mettre à jour — établissements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/schools/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{id}/>
- **Résumé :** Supprimer — établissements
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — établissements. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/schools/{id}/logo/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{id}/logo/>
- **Résumé :** Téléverser le logo de l'établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `multipart/form-data` (obligatoire) : `SchoolLogoUpload` — `logo` *
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `School` — `id` *, `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `owner_name` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Remplace le logo de l'établissement (permission `school.edit`).

### `DELETE /api/schools/{id}/logo/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{id}/logo/>
- **Résumé :** Supprimer le logo de l'établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Retire le logo de l'établissement (permission `school.edit`).

### `POST /api/schools/{id}/setup/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{id}/setup/>
- **Résumé :** Initialiser un établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `School` — `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `School` — `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `is_active`; `multipart/form-data` (obligatoire) : `School` — `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `School` — `id` *, `name` *, `legal_name`, `logo`, `address`, `phone`, `email`, `website`, `approval_number`, `active_currencies`, `owner`, `owner_name` *, `is_active`, `created_at` *, `updated_at` *
- **Description :** Crée les paramètres et données initiales de l'établissement dans une opération atomique.

### `GET /api/schools/{school_pk}/memberships/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{school_pk}/memberships/>
- **Résumé :** Lister — adhésions à un établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `school_pk` (chemin, obligatoire, integer), `ordering` (requête, facultatif, string), `page` (requête, facultatif, integer), `page_size` (requête, facultatif, integer), `search` (requête, facultatif, string)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `PaginatedUserSchoolMembershipList` — `count` *, `next`, `previous`, `results` *
- **Description :** Lister — adhésions à un établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `POST /api/schools/{school_pk}/memberships/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{school_pk}/memberships/>
- **Résumé :** Créer — adhésions à un établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `school_pk` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `UserSchoolMembership` — `user` *, `role`, `direction`, `cash_box`, `is_primary`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `UserSchoolMembership` — `user` *, `role`, `direction`, `cash_box`, `is_primary`, `is_active`; `multipart/form-data` (obligatoire) : `UserSchoolMembership` — `user` *, `role`, `direction`, `cash_box`, `is_primary`, `is_active`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `UserSchoolMembership` — `id` *, `user` *, `user_name` *, `school` *, `school_name` *, `role`, `role_display` *, `direction`, `cash_box`, `is_primary`, `is_active`
- **Description :** Créer — adhésions à un établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/schools/{school_pk}/memberships/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{school_pk}/memberships/{id}/>
- **Résumé :** Consulter — adhésions à un établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer), `school_pk` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `UserSchoolMembership` — `id` *, `user` *, `user_name` *, `school` *, `school_name` *, `role`, `role_display` *, `direction`, `cash_box`, `is_primary`, `is_active`
- **Description :** Consulter — adhésions à un établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `PATCH /api/schools/{school_pk}/memberships/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{school_pk}/memberships/{id}/>
- **Résumé :** Mettre à jour — adhésions à un établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer), `school_pk` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedUserSchoolMembership` — `user`, `role`, `direction`, `cash_box`, `is_primary`, `is_active`; `application/x-www-form-urlencoded` (facultatif) : `PatchedUserSchoolMembership` — `user`, `role`, `direction`, `cash_box`, `is_primary`, `is_active`; `multipart/form-data` (facultatif) : `PatchedUserSchoolMembership` — `user`, `role`, `direction`, `cash_box`, `is_primary`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `UserSchoolMembership` — `id` *, `user` *, `user_name` *, `school` *, `school_name` *, `role`, `role_display` *, `direction`, `cash_box`, `is_primary`, `is_active`
- **Description :** Mettre à jour — adhésions à un établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `DELETE /api/schools/{school_pk}/memberships/{id}/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{school_pk}/memberships/{id}/>
- **Résumé :** Supprimer — adhésions à un établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `id` (chemin, obligatoire, integer), `school_pk` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Supprimer — adhésions à un établissement. Les paramètres, le corps de la requête et la réponse sont décrits dans les schémas ci-dessous. Les contrôles d'accès et de périmètre propres à cette route sont appliqués par le serveur.

### `GET /api/schools/{school_pk}/roles/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{school_pk}/roles/>
- **Résumé :** Lister les rôles d'un établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `school_pk` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : Liste de `SchoolRole` — `code` *, `name`, `description`, `permissions`, `is_active`, `is_system` *, `scope` *, `is_customized` *, `default_permissions` *, `users_count` *
- **Description :** Renvoie les rôles applicables dans l'établissement : définition propre (`override` ou `school`) ou définition globale (`global`).

### `POST /api/schools/{school_pk}/roles/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{school_pk}/roles/>
- **Résumé :** Créer un rôle propre à l'établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `school_pk` (chemin, obligatoire, integer)
- **Corps :** `application/json` (obligatoire) : `SchoolRole` — `code` *, `name`, `description`, `permissions`, `is_active`; `application/x-www-form-urlencoded` (obligatoire) : `SchoolRole` — `code` *, `name`, `description`, `permissions`, `is_active`; `multipart/form-data` (obligatoire) : `SchoolRole` — `code` *, `name`, `description`, `permissions`, `is_active`
- **Réponses :** `201` — Ressource créée avec succès.; application/json : `SchoolRole` — `code` *, `name`, `description`, `permissions`, `is_active`, `is_system` *, `scope` *, `is_customized` *, `default_permissions` *, `users_count` *
- **Description :** Crée un type d'utilisateur disponible uniquement dans cet établissement (permission `roles.manage`).

### `GET /api/schools/{school_pk}/roles/{code}/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{school_pk}/roles/{code}/>
- **Résumé :** Consulter un rôle dans un établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `code` (chemin, obligatoire, string), `school_pk` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SchoolRole` — `code` *, `name`, `description`, `permissions`, `is_active`, `is_system` *, `scope` *, `is_customized` *, `default_permissions` *, `users_count` *
- **Description :** Renvoie les permissions effectives du rôle dans l'établissement et celles de la définition globale.

### `PATCH /api/schools/{school_pk}/roles/{code}/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{school_pk}/roles/{code}/>
- **Résumé :** Adapter un rôle pour un établissement
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `code` (chemin, obligatoire, string), `school_pk` (chemin, obligatoire, integer)
- **Corps :** `application/json` (facultatif) : `PatchedSchoolRole` — `code`, `name`, `description`, `permissions`, `is_active`; `application/x-www-form-urlencoded` (facultatif) : `PatchedSchoolRole` — `code`, `name`, `description`, `permissions`, `is_active`; `multipart/form-data` (facultatif) : `PatchedSchoolRole` — `code`, `name`, `description`, `permissions`, `is_active`
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SchoolRole` — `code` *, `name`, `description`, `permissions`, `is_active`, `is_system` *, `scope` *, `is_customized` *, `default_permissions` *, `users_count` *
- **Description :** Modifie le libellé, les permissions ou l'activation du rôle pour cet établissement seulement (permission `roles.manage`).

### `DELETE /api/schools/{school_pk}/roles/{code}/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{school_pk}/roles/{code}/>
- **Résumé :** Supprimer l'adaptation d'un rôle
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `code` (chemin, obligatoire, string), `school_pk` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `204` — Opération effectuée sans contenu de réponse.
- **Description :** Revient à la définition globale, ou supprime un rôle propre à l'établissement non attribué.

### `POST /api/schools/{school_pk}/roles/{code}/reset/`

- **URL de production :** <https://api.codegrowthalive.com/api/schools/{school_pk}/roles/{code}/reset/>
- **Résumé :** Rétablir la définition globale d'un rôle
- **Accès :** Authentification requise ; permissions et périmètre contrôlés par l’API.
- **Paramètres :** `code` (chemin, obligatoire, string), `school_pk` (chemin, obligatoire, integer)
- **Corps :** Aucun corps déclaré.
- **Réponses :** `200` — Requête traitée avec succès.; application/json : `SchoolRole` — `code` *, `name`, `description`, `permissions`, `is_active`, `is_system` *, `scope` *, `is_customized` *, `default_permissions` *, `users_count` *
- **Description :** Supprime l'adaptation du rôle pour cet établissement et renvoie la définition globale.
