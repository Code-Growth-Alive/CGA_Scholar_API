# Audit de sécurité — CGA Scholar

## Portée et limites

Ce document décrit les mécanismes visibles dans le code du dépôt et les
vérifications exécutables avec ses tests. Il ne constitue pas un test
d'intrusion, un audit indépendant, ni une validation de la configuration de
l'hébergeur. L'absence de vulnérabilité ne peut pas être conclue de la seule
présence d'un middleware ou d'une permission.

## Menaces et contrôles observés

| Menace | Contrôle présent | Limite à vérifier |
|---|---|---|
| Accès inter-établissements | Résolution du périmètre, filtrage de queryset et validation de relations dans les vues qui appliquent les mixins ; réponses sans divulgation d'objets hors périmètre. | Les garanties sont principalement applicatives ; chaque vue personnalisée, action et appel ORM direct doit être couvert. Pas de RLS ni contrainte composite universelle. |
| Élévation de privilèges | Permissions par rôle ; garde sur les attributions de rôle ; actions plateforme réservées aux comptes autorisés. | Confirmer les permissions effectives dans le contexte de chaque établissement et leurs modifications dans le temps. |
| Actions excessives d'un caissier | Lecture limitée des élèves/classes et restrictions de création/configuration financière. | Vérifier les listes blanches de champs et tous les endpoints de paiement et de recherche. |
| Paiement dupliqué | Idempotence des transactions par établissement, clé de corps ou en-tête, contrainte d'unicité sur les clés non nulles. | Les clients doivent réutiliser la même clé lors d'un retry logique ; tester le comportement concurrent sur le moteur de production. |
| Modification d'historique financier | Écritures d'affectation protégées contre les modifications ordinaires ; extournes et journal d'audit dédiés. | Le journal n'est pas à lui seul une preuve d'immutabilité face à un administrateur de base de données. |
| Rejeu de synchronisation | Unicité de `(school, batch_id)` et `(school, client_uuid)` ; résultats et conflits enregistrés. | La charge utile entrante complète n'est pas conservée ; le client doit maintenir son outbox. |
| Brute force et abus de routes | Throttles configurés pour l'authentification, les imports, la synchronisation et certaines routes publiques. | Les seuils doivent être ajustés à l'usage réel et au nombre d'instances ; vérifier le proxy et les adresses client transmises. |
| Clickjacking et contenu mal typé | En-têtes de sécurité incluant `X-Frame-Options`, `X-Content-Type-Options` et `Permissions-Policy`. | Vérifier les en-têtes sur l'URL publique, y compris les pages d'erreur et ressources du proxy. |
| Exécution de scripts et ressources tierces | CSP configurable et appliquée en production selon la configuration. | La CSP doit être ajustée au frontend réel et validée sans assouplissement inutile. |
| Vol d'identifiants de session | Cookies Django paramétrés HttpOnly, Secure et SameSite ; mécanisme de révocation des refresh tokens. | Les JWT sont renvoyés dans le corps JSON et non posés en cookie HttpOnly. Le frontend web doit choisir une stratégie de stockage résistante au vol XSS. |

## Configuration à maintenir

- Utiliser HTTPS partout en production et configurer correctement la terminaison
  TLS ainsi que le schéma transmis par le reverse proxy.
- Vérifier `SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SECURE`,
  `SESSION_COOKIE_SAMESITE`, les options CSRF et HSTS dans l'environnement
  réellement déployé.
- Définir explicitement `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS` et
  `CSRF_TRUSTED_ORIGINS`. Ne pas utiliser d'origine générique pour contourner
  une erreur d'intégration.
- Garder CSP en mode enforce en production, puis ajuster ses directives sur
  les ressources effectivement nécessaires. Le mode report-only sert à la
  phase de préparation, pas comme configuration finale.
- Charger les secrets de signature JWT, SMTP et base de données depuis des
  variables protégées ou un gestionnaire de secrets ; ne pas versionner `.env`.
- Si MySQL est utilisé, créer un utilisateur SQL dédié avec droits minimaux et
  configurer `utf8mb4`. Le moteur n'enlève pas l'obligation de contrôler
  `school_id` dans les opérations applicatives.
- Limiter l'accès aux journaux, ne pas y écrire mots de passe, jetons ou corps
  financiers non nécessaires et protéger les fichiers de sauvegarde.

## Vérifications conseillées avant déploiement

1. Exécuter tous les tests backend et tester migrations/schema sur le moteur
   cible.
2. Tester les rôles et accès croisés par établissement pour chaque action
   customisée et chaque méthode d'écriture.
3. Vérifier les en-têtes, CSP, CORS, cookies, CSRF, limites de débit et
   redirections HTTPS à travers le vrai reverse proxy.
4. Tester le rejeu concurrent de paiement et de lots de synchronisation.
5. Vérifier les journaux, les secrets, les sauvegardes et une restauration.
6. Faire effectuer un test d'intrusion indépendant avant une mise en service
   exposée à Internet.

## Validation automatisée

Les tests du dépôt couvrent notamment l'isolation d'établissement sur des
parcours sélectionnés, les permissions caissier, les en-têtes, l'idempotence,
les affectations financières, les extournes, la synchronisation et les imports.
Ils ne remplacent pas les vérifications listées ci-dessus. Les résultats
exécutés pour cette révision sont consignés dans
[`TECHNICAL_AUDIT.md`](TECHNICAL_AUDIT.md).
