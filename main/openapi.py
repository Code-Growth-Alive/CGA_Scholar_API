"""Traductions françaises des libellés visibles dans le schéma OpenAPI."""

HTTP_METHODS = {"get", "post", "put", "patch", "delete"}

TAG_LABELS = {
    "allocation-rules": "Règles d'affectation",
    "allocations": "Affectations financières",
    "approval-requests": "Demandes d'approbation",
    "assignments": "Affectations pédagogiques",
    "attachments": "Pièces justificatives",
    "attendance": "Présences",
    "audit": "Journal d'audit",
    "auth": "Authentification",
    "bulk": "Imports en masse",
    "cash-boxes": "Caisses",
    "cash-closures": "Clôtures de caisse",
    "cashier": "Espace caissier",
    "classes": "Classes",
    "dashboard": "Tableaux de bord",
    "debts": "Dettes scolaires",
    "directions": "Directions",
    "exchange-rates": "Taux de change",
    "expense-categories": "Catégories de dépenses",
    "features": "Fonctionnalités",
    "fee-items": "Rubriques de frais",
    "fee-scales": "Barèmes de frais",
    "finance": "Rapports financiers",
    "installments": "Échéances",
    "me": "Mon compte",
    "payslip-lines": "Lignes de paie",
    "payslips": "Fiches de paie",
    "permissions": "Catalogue des permissions",
    "platform": "Administration de la plateforme",
    "plans": "Forfaits",
    "public": "Données publiques",
    "roles": "Types d'utilisateurs",
    "salary-advances": "Avances sur salaire",
    "salary-contracts": "Contrats de salaire",
    "school-years": "Années scolaires",
    "schools": "Établissements",
    "settings": "Paramètres d'établissement",
    "staff": "Personnel",
    "student-class-histories": "Historique des classes",
    "students": "Élèves",
    "subscriptions": "Abonnements",
    "sync": "Synchronisation",
    "transactions": "Transactions",
    "users": "Utilisateurs",
}

RESOURCE_LABELS = {
    "allocation-rules": "règles d'affectation",
    "allocations": "affectations financières",
    "approval-requests": "demandes d'approbation",
    "assignments": "affectations pédagogiques",
    "attachments": "pièces justificatives",
    "batches": "lots de synchronisation",
    "cash-boxes": "caisses",
    "cash-closures": "clôtures de caisse",
    "classes": "classes",
    "corrections": "corrections de présence",
    "debts": "dettes scolaires",
    "directions": "directions",
    "devices": "appareils de synchronisation",
    "exchange-rates": "taux de change",
    "expense-categories": "catégories de dépenses",
    "features": "fonctionnalités",
    "fee-items": "rubriques de frais",
    "fee-scales": "barèmes de frais",
    "installments": "échéances",
    "lines": "lignes de présence",
    "memberships": "adhésions à un établissement",
    "payslip-lines": "lignes de paie",
    "payslips": "fiches de paie",
    "plans": "forfaits",
    "roles": "types d'utilisateurs",
    "salary-advances": "avances sur salaire",
    "salary-contracts": "contrats de salaire",
    "school-years": "années scolaires",
    "schools": "établissements",
    "settings": "paramètres d'établissement",
    "staff": "membres du personnel",
    "student-class-histories": "historiques de classe",
    "students": "élèves",
    "subscriptions": "abonnements",
    "transactions": "transactions",
    "users": "utilisateurs",
}

SPECIAL_OPERATIONS = {
    ("/api/auth/login/", "post"): (
        "Se connecter",
        "Authentifie un compte avec son adresse e-mail ou son nom d'utilisateur et renvoie les jetons JWT ainsi que le profil.",
    ),
    ("/api/auth/register/", "post"): (
        "Créer un compte",
        "Crée un compte utilisateur. Son activation dépend de la configuration du serveur.",
    ),
    ("/api/auth/signup/", "post"): (
        "Créer un compte (alias)",
        "Alias de la route d'inscription `/api/auth/register/`.",
    ),
    ("/api/auth/refresh/", "post"): (
        "Renouveler un jeton",
        "Échange un jeton de renouvellement valide contre un nouveau jeton d'accès.",
    ),
    ("/api/auth/verify/", "post"): (
        "Vérifier un jeton",
        "Vérifie la validité du jeton JWT fourni.",
    ),
    ("/api/auth/logout/", "post"): (
        "Se déconnecter",
        "Révoque le jeton de renouvellement fourni en l'ajoutant à la liste de révocation.",
    ),
    ("/api/auth/change-password/", "post"): (
        "Changer le mot de passe",
        "Modifie le mot de passe du compte authentifié après vérification de l'ancien mot de passe.",
    ),
    ("/api/auth/forgot-password/", "post"): (
        "Demander une réinitialisation du mot de passe",
        "Demande l'envoi d'un lien de réinitialisation sans révéler si l'adresse correspond à un compte.",
    ),
    ("/api/auth/reset-password/", "post"): (
        "Réinitialiser le mot de passe",
        "Définit un nouveau mot de passe à partir de l'identifiant et du jeton de réinitialisation.",
    ),
    ("/api/me/", "get"): (
        "Consulter mon profil",
        "Renvoie le profil authentifié, son rôle effectif et ses périmètres d'établissement.",
    ),
    ("/api/me/", "patch"): (
        "Modifier mon profil",
        "Met à jour les champs de profil modifiables du compte authentifié.",
    ),
    ("/api/me/active-school/", "post"): (
        "Choisir l'établissement actif",
        "Sélectionne un établissement auquel le compte a accès et mémorise ce choix dans la session.",
    ),
    ("/api/me/active-school/", "delete"): (
        "Réinitialiser l'établissement actif",
        "Efface le choix d'établissement actif de la session.",
    ),
    ("/api/attendance/reports/", "get"): (
        "Consulter les rapports de présence",
        "Produit un rapport agrégé par jour, semaine ou mois, avec les filtres de période, de personnel et de direction.",
    ),
    ("/api/bulk/imports/", "get"): (
        "Lister les imports récents",
        "Renvoie jusqu'aux 50 travaux d'import les plus récents pour l'établissement sélectionné.",
    ),
    ("/api/bulk/imports/", "post"): (
        "Prévisualiser un import CSV",
        "Valide un fichier CSV et crée un aperçu ligne par ligne sans importer immédiatement les enregistrements.",
    ),
    ("/api/finance/revenue-allocation/", "get"): (
        "Consulter le rapport de répartition des recettes",
        "Renvoie les montants collectés, affectés, dépensés et disponibles ainsi que les indicateurs de rapprochement.",
    ),
    ("/api/platform/overview/", "get"): (
        "Consulter la synthèse de la plateforme",
        "Renvoie les principaux décomptes de la plateforme. Réservé à l'administrateur de plateforme.",
    ),
    ("/api/platform/owners/", "get"): (
        "Lister les établissements et leurs responsables",
        "Recherche les établissements et leurs responsables selon les filtres disponibles. Réservé à l'administrateur de plateforme.",
    ),
    ("/api/platform/users/", "get"): (
        "Lister les utilisateurs de la plateforme",
        "Renvoie au plus 100 utilisateurs, éventuellement filtrés par établissement. Réservé à l'administrateur de plateforme.",
    ),
    ("/api/platform/plans/", "post"): (
        "Créer un forfait",
        "Crée un forfait commercial. Réservé à l'administrateur de plateforme.",
    ),
    ("/api/schools/{id}/setup/", "post"): (
        "Initialiser un établissement",
        "Crée les paramètres et données initiales de l'établissement dans une opération atomique.",
    ),
    ("/api/school-years/{id}/activate/", "post"): (
        "Activer une année scolaire",
        "Active l'année scolaire ciblée et désactive l'année précédemment active pour cet établissement.",
    ),
    ("/api/school-years/{id}/copy-fee-scales/", "post"): (
        "Copier les barèmes de frais",
        "Copie les barèmes d'une année scolaire source vers l'année ciblée, avec une éventuelle augmentation.",
    ),
    ("/api/school-years/{id}/generate-debts/", "post"): (
        "Générer les dettes scolaires",
        "Génère les dettes à partir des barèmes applicables à l'année scolaire ciblée.",
    ),
    ("/api/attendance/sessions/{id}/mark-all-present/", "post"): (
        "Marquer tous les élèves présents",
        "Marque comme présents les élèves de la séance ciblée, sous réserve des règles de verrouillage et de rôle.",
    ),
    ("/api/attendance/sessions/{id}/unlock/", "post"): (
        "Déverrouiller une séance de présence",
        "Déverrouille la séance ciblée selon les permissions métier.",
    ),
    ("/api/attendance/sessions/{id}/validate/", "post"): (
        "Valider une séance de présence",
        "Valide et verrouille la séance ciblée selon les permissions métier.",
    ),
    ("/api/cash-boxes/{id}/journal/", "get"): (
        "Consulter le journal d'une caisse",
        "Renvoie les opérations de caisse accessibles pour l'établissement et les filtres fournis.",
    ),
    ("/api/debts/{id}/discount/", "post"): (
        "Appliquer une remise à une dette",
        "Enregistre une remise sur la dette ciblée sous réserve des contrôles et autorisations métier.",
    ),
    ("/api/payslips/{id}/approve/", "post"): (
        "Approuver une fiche de paie",
        "Approuve la fiche de paie ciblée si son état et les autorisations le permettent.",
    ),
    ("/api/payslips/{id}/pay/", "post"): (
        "Enregistrer le paiement d'une fiche de paie",
        "Le percepteur paie sur sa caisse une fiche de paie validée par le promoteur (permission `finance.disburse`).",
    ),
    ("/api/transactions/{id}/approve/", "post"): (
        "Valider une sortie (promoteur)",
        "Valide une sortie en attente : elle passe à « Approuvé — à décaisser » et attend la sortie d'argent par le percepteur. Une entrée en attente (synchronisation) est comptabilisée.",
    ),
    ("/api/transactions/{id}/reject/", "post"): (
        "Rejeter une transaction",
        "Rejette une sortie non encore décaissée (en attente ou validée) avec un motif obligatoire.",
    ),
    ("/api/transactions/{id}/disburse/", "post"): (
        "Décaisser une sortie validée (percepteur)",
        "Effectue la sortie d'argent d'une dépense validée par le promoteur, sur la caisse du percepteur, dans la limite du solde en espèces. La transaction est alors comptabilisée.",
    ),
    ("/api/transactions/{id}/reverse/", "post"): (
        "Extourner une transaction",
        "Crée une écriture inverse liée à l'originale et requiert un motif.",
    ),
    ("/api/users/{id}/reset-password/", "post"): (
        "Réinitialiser le mot de passe d'un utilisateur",
        "Réinitialise le mot de passe (valeur fournie ou mot de passe par défaut) et impose son changement à la prochaine connexion.",
    ),
    ("/api/users/pending/", "get"): (
        "Lister les inscriptions en attente",
        "Renvoie les comptes auto-inscrits qui attendent l'activation par un administrateur.",
    ),
    ("/api/users/{id}/approve/", "post"): (
        "Approuver une inscription",
        "Active un compte auto-inscrit, lui attribue un rôle et l'affecte à un établissement.",
    ),
    ("/api/users/{id}/activate/", "post"): (
        "Activer un compte utilisateur",
        "Réactive un compte utilisateur désactivé.",
    ),
    ("/api/users/{id}/deactivate/", "post"): (
        "Désactiver un compte utilisateur",
        "Désactive un compte utilisateur sans le supprimer.",
    ),
    ("/api/schools/{school_pk}/roles/", "get"): (
        "Lister les rôles d'un établissement",
        "Renvoie les rôles applicables dans l'établissement : définition propre (`override` ou `school`) ou définition globale (`global`).",
    ),
    ("/api/schools/{school_pk}/roles/", "post"): (
        "Créer un rôle propre à l'établissement",
        "Crée un type d'utilisateur disponible uniquement dans cet établissement (permission `roles.manage`).",
    ),
    ("/api/schools/{school_pk}/roles/{code}/", "get"): (
        "Consulter un rôle dans un établissement",
        "Renvoie les permissions effectives du rôle dans l'établissement et celles de la définition globale.",
    ),
    ("/api/schools/{school_pk}/roles/{code}/", "patch"): (
        "Adapter un rôle pour un établissement",
        "Modifie le libellé, les permissions ou l'activation du rôle pour cet établissement seulement (permission `roles.manage`).",
    ),
    ("/api/schools/{school_pk}/roles/{code}/", "delete"): (
        "Supprimer l'adaptation d'un rôle",
        "Revient à la définition globale, ou supprime un rôle propre à l'établissement non attribué.",
    ),
    ("/api/schools/{school_pk}/roles/{code}/reset/", "post"): (
        "Rétablir la définition globale d'un rôle",
        "Supprime l'adaptation du rôle pour cet établissement et renvoie la définition globale.",
    ),
    ("/api/roles/{code}/reset/", "post"): (
        "Rétablir les permissions d'un rôle système",
        "Rétablit les permissions par défaut d'un rôle système.",
    ),
    ("/api/permissions/", "get"): (
        "Consulter le catalogue des permissions",
        "Renvoie les permissions disponibles, regroupées par domaine, pour configurer les types d'utilisateurs.",
    ),
    ("/api/me/active-school-year/", "post"): (
        "Choisir l'année scolaire active",
        "Mémorise dans la session l'année scolaire utilisée pour filtrer les listes.",
    ),
    ("/api/me/active-school-year/", "delete"): (
        "Réinitialiser l'année scolaire active",
        "Efface le choix d'année scolaire de la session.",
    ),
    ("/api/public/app-info/", "get"): (
        "Consulter les informations de l'application",
        "Renvoie le nom, la version, l'environnement et les logos de l'application déployée.",
    ),
    ("/api/schools/{id}/logo/", "post"): (
        "Téléverser le logo de l'établissement",
        "Remplace le logo de l'établissement (permission `school.edit`).",
    ),
    ("/api/schools/{id}/logo/", "delete"): (
        "Supprimer le logo de l'établissement",
        "Retire le logo de l'établissement (permission `school.edit`).",
    ),
    ("/api/school-years/{id}/summary/", "get"): (
        "Consulter le bilan d'une année scolaire",
        "Renvoie les effectifs, dettes et encaissements de l'année scolaire ciblée.",
    ),
    ("/api/students/{id}/record/", "get"): (
        "Consulter le dossier d'un élève",
        "Renvoie l'identité, l'historique des classes et, selon les permissions, la situation financière.",
    ),
    ("/api/approval-requests/{id}/approve/", "post"): (
        "Approuver une demande",
        "Approuve la demande et exécute l'opération demandée (permission `approvals.decide`).",
    ),
    ("/api/approval-requests/{id}/reject/", "post"): (
        "Rejeter une demande",
        "Rejette la demande sans exécuter l'opération (permission `approvals.decide`).",
    ),
    ("/api/approval-requests/{id}/cancel/", "post"): (
        "Annuler ma demande",
        "Annule une demande en attente créée par le compte connecté.",
    ),
    ("/api/transactions/summary/", "get"): (
        "Consulter le résumé des entrées et sorties",
        "Totalise les entrées et les sorties visibles par devise.",
    ),
    ("/api/exchange-rates/current/", "get"): (
        "Consulter le taux de change en vigueur",
        "Renvoie le taux de change le plus récent de l'établissement.",
    ),
    ("/api/fee-items/{id}/configure-scales/", "post"): (
        "Configurer les barèmes d'une rubrique",
        "Applique un même montant aux classes visées par la rubrique et génère les dettes des élèves inscrits.",
    ),
}

ACTION_LABELS = {
    "activity": "Consulter l'activité de la plateforme",
    "activate": "Activer un établissement",
    "deactivate": "Désactiver un établissement",
    "owner": "Gérer le responsable d'un établissement",
    "promoter": "Créer un promoteur pour un établissement",
}

RESPONSE_DESCRIPTIONS = {
    "200": "Requête traitée avec succès.",
    "201": "Ressource créée avec succès.",
    "202": "Requête acceptée pour traitement.",
    "204": "Opération effectuée sans contenu de réponse.",
    "400": "Requête invalide ou données non valides.",
    "401": "Authentification requise ou jeton invalide.",
    "403": "Accès interdit pour ce compte ou ce périmètre.",
    "404": "Ressource introuvable ou hors du périmètre autorisé.",
    "405": "Méthode HTTP non autorisée pour cette route.",
    "409": "Conflit d'état, de version ou de contrainte d'unicité.",
    "413": "Fichier ou contenu trop volumineux.",
    "415": "Format de contenu non pris en charge.",
    "429": "Limite de requêtes dépassée ; réessayez ultérieurement.",
    "500": "Erreur interne du serveur.",
}


def _static_segments(path):
    return [
        segment
        for segment in path.strip("/").split("/")
        if segment != "api" and not segment.startswith("{")
    ]


def _summary(path, method, tags):
    special = SPECIAL_OPERATIONS.get((path, method))
    if special:
        return special[0]

    segments = _static_segments(path)
    if segments and segments[-1] in ACTION_LABELS:
        return ACTION_LABELS[segments[-1]]

    tag = tags[0] if tags else ""
    resource = RESOURCE_LABELS.get(
        segments[-1] if segments else "",
        TAG_LABELS.get(tag, tag.replace("-", " ")),
    )
    has_detail_id = path.strip("/").split("/")[-1].startswith("{")

    if method == "get":
        verb = "Consulter" if has_detail_id else "Lister"
    elif method == "post":
        verb = "Créer"
    elif method == "put":
        verb = "Remplacer"
    elif method == "patch":
        verb = "Mettre à jour"
    else:
        verb = "Supprimer"
    return f"{verb} — {resource}"


def postprocess_french_schema(result, generator, request, public):
    """Ajoute des titres, tags et descriptions français à chaque opération."""
    translated_tags = {}

    for path, path_item in result.get("paths", {}).items():
        for method, operation in path_item.items():
            if method.lower() not in HTTP_METHODS or not isinstance(operation, dict):
                continue

            original_tags = operation.get("tags", [])
            original_tag = original_tags[0] if original_tags else "API"
            translated_tag = TAG_LABELS.get(original_tag, original_tag)
            operation["tags"] = [translated_tag]
            translated_tags[translated_tag] = original_tag

            special = SPECIAL_OPERATIONS.get((path, method.lower()))
            title = _summary(path, method.lower(), original_tags)
            operation["summary"] = title
            operation["description"] = (
                special[1]
                if special
                else (
                    f"{title}. Les paramètres, le corps de la requête et la réponse "
                    "sont décrits dans les schémas ci-dessous. Les contrôles d'accès "
                    "et de périmètre propres à cette route sont appliqués par le serveur."
                )
            )

            for code, response in operation.get("responses", {}).items():
                if isinstance(response, dict) and code in RESPONSE_DESCRIPTIONS:
                    response["description"] = RESPONSE_DESCRIPTIONS[code]

    result["tags"] = [
        {
            "name": label,
            "description": (
                "Routes publiques limitées aux informations explicitement publiables."
                if original == "public"
                else f"Opérations relatives à {label.lower()}. Les permissions applicables sont vérifiées par le serveur."
            ),
        }
        for label, original in sorted(translated_tags.items())
    ]

    for scheme in result.get("components", {}).get("securitySchemes", {}).values():
        if isinstance(scheme, dict) and scheme.get("type") == "http":
            scheme["description"] = (
                "Jeton d'accès JWT. Envoyer l'en-tête "
                "`Authorization: Bearer <jeton_access>`."
            )

    return result
