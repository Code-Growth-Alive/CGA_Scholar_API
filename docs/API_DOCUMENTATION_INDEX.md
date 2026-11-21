# Index de la Documentation API - CGA Scholar

## 📚 Vue d'ensemble

Cette documentation couvre complètement l'API REST de CGA Scholar avec **180+ endpoints** organisés en **11 modules**.

**Serveur :** `https://api.codegrowthalive.com` (Production) | `http://localhost:8000` (Local)  
**Préfixe API :** `/api`  
**Documentation Interactive :** `{serveur}/api/docs/`

---

## 🚀 Pour Commencer

### 1. **[API_QUICK_START.md](API_QUICK_START.md)** ⭐ COMMENCER ICI
- **Pour :** Nouveaux utilisateurs
- **Contient :**
  - Installation & setup en 6 étapes
  - Exemple de connexion
  - 15 comptes de test disponibles
  - 5 cas d'usage courants
  - Troubleshooting rapide

### 2. **[API_URLS_BY_MODULE.md](API_URLS_BY_MODULE.md)** 📌 RÉFÉRENCE RAPIDE
- **Pour :** Développeurs cherchant une URL spécifique
- **Contient :**
  - Toutes les URLs par module (11 sections)
  - Méthodes HTTP (GET, POST, PUT, PATCH, DELETE)
  - Liens vers la production
  - Tableau récapitulatif des statistiques

---

## 📖 Documentation Détaillée

### 3. **[API_URLS_COMPLETE.md](API_URLS_COMPLETE.md)** 📋 CATALOGUE COMPLET
- **Pour :** Vue d'ensemble de tous les endpoints
- **Contient :**
  - 180+ endpoints organisés par module
  - 11 modules (Auth, Academic, Attendance, Fees, Treasury, Payroll, SaaS, Admin, Bulks, Sync, Platform)
  - Paramètres de requête
  - Codes de réponse
  - Descriptions détaillées

### 4. **[API_ENDPOINTS_DETAILS.md](API_ENDPOINTS_DETAILS.md)** 🔍 SCHÉMAS & EXEMPLES
- **Pour :** Comprendre les structures de données
- **Contient :**
  - Schémas JSON complets
  - Paramètres et types (string, integer, boolean, date, etc.)
  - Réponses HTTP (200, 201, 400, 401, 403, etc.)
  - 25+ endpoints détaillés avec exemples
  - Codes d'erreur courants

---

## 🗂️ Données de Démonstration

### 5. **[SEEDDATA_EXAMPLES.md](SEEDDATA_EXAMPLES.md)** 🎯 DONNÉES & EXEMPLES
- **Pour :** Comprendre les données seedées
- **Contient :**
  - 15 comptes utilisateurs avec rôles
  - Données créées (1 école, 2 directions, 3 classes, 5 élèves, etc.)
  - 10+ exemples d'appels API avec réponses
  - Connexion, lister ressources, rapports
  - Structure complète du seeddata

### 6. **[SEEDDATA_TESTS.md](SEEDDATA_TESTS.md)** ✅ TEST & VALIDATION
- **Pour :** Valider et tester les données
- **Contient :**
  - Guide de lancement des tests
  - 10 tests automatiques couvrant tous les scénarios
  - Validation manuelle en base de données
  - Vérification API complète (curl)
  - Dépannage courant
  - Checklist de validation (25 points)

---

## 📚 Documentation Existante

### 7. **[API_DOCUMENTATION.md](API_DOCUMENTATION.md)** 📖 GUIDE GÉNÉRAL
- **Pour :** Vue d'ensemble et conventions
- **Contient :**
  - Authentification JWT
  - Sélection d'établissement
  - Conventions de requête/réponse
  - Import CSV
  - Périmètres & permissions

### 8. **[API_ENDPOINTS.md](API_ENDPOINTS.md)** 📋 CATALOGUE ORIGINAL
- **Pour :** Référence historique
- **Contient :**
  - 255 opérations sur 125 chemins
  - Format documentaire statique
  - Généré depuis OpenAPI

### 9. **[DEMO_DATA.md](DEMO_DATA.md)** 🗂️ DONNÉES COMPLÈTES
- **Pour :** Référence complète du seed
- **Contient :**
  - Génération & réinitialisation
  - 15 comptes détaillés
  - Contenu créé par type
  - 4 exemples d'API
  - 7 notes sur l'isolation et trésorerie

---

## 🎯 Tableau d'Orientation

| Besoin | Document | Section |
|--------|----------|---------|
| Je veux démarrer rapidement | [API_QUICK_START.md](API_QUICK_START.md) | 🚀 Installation |
| Je cherche une URL spécifique | [API_URLS_BY_MODULE.md](API_URLS_BY_MODULE.md) | Par module |
| Je veux le catalogue complet | [API_URLS_COMPLETE.md](API_URLS_COMPLETE.md) | Tous endpoints |
| Je veux voir les schémas JSON | [API_ENDPOINTS_DETAILS.md](API_ENDPOINTS_DETAILS.md) | Schémas |
| Je veux tester l'API | [SEEDDATA_EXAMPLES.md](SEEDDATA_EXAMPLES.md) | Exemples curl |
| Je veux valider les tests | [SEEDDATA_TESTS.md](SEEDDATA_TESTS.md) | Tests + validation |
| Je veux comprendre les données | [DEMO_DATA.md](DEMO_DATA.md) | Données complètes |
| Je cherche de la documentation générale | [API_DOCUMENTATION.md](API_DOCUMENTATION.md) | Guide général |

---

## 🔐 Authentification

### Accès Rapide

```bash
# 1. Installation
python manage.py migrate
python manage.py seed_demo

# 2. Lancer le serveur
python manage.py runserver

# 3. Se connecter
curl -X POST "http://localhost:8000/api/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"username":"directeur","password":"password@2026"}'

# 4. Utiliser le token
export TOKEN="eyJ0eXAi..."
curl "http://localhost:8000/api/me/" \
  -H "Authorization: Bearer $TOKEN"
```

### Comptes Disponibles

| Compte | Email | Rôle | Type |
|--------|-------|------|------|
| `admin` | admin@cgascholar.local | CGA_ADMIN | Superuser |
| `directeur` | directeur@cgascholar.local | DIRECTOR | Admin |
| `caissier` | caissier@cgascholar.local | CASHIER | Admin |
| `eleve1` | eleve1@cgascholar.local | — | Étudiant |

👉 Tous avec `password@2026` - Voir [SEEDDATA_EXAMPLES.md](SEEDDATA_EXAMPLES.md) pour la liste complète

---

## 📊 Statistiques

| Élément | Nombre |
|---------|--------|
| **Total endpoints** | 180+ |
| **Modules** | 11 |
| **Ressources** | 37 |
| **Routes GET** | ~60 |
| **Routes POST** | ~50 |
| **Routes PUT** | ~25 |
| **Routes PATCH** | ~25 |
| **Routes DELETE** | ~20 |
| **Comptes de test** | 15 |
| **Tests automatiques** | 10 |
| **Données seedées** | 100+ objets |

---

## 🔗 Ressources Externes

| Ressource | URL | Accès |
|-----------|-----|-------|
| **Swagger UI** | `{base}/api/docs/` | Interactif |
| **OpenAPI Schema** | `{base}/api/schema/` | JSON |
| **ReDoc** | `{base}/api/redoc/` | HTML |
| **Admin Django** | `{base}/admin/` | Staff only |
| **GitHub** | github.com/DestinBir/CGA_Scholar | Public |

---

## 📌 Notes Importantes

### Sécurité
⚠️ Le mot de passe `password@2026` est **public pour démo uniquement**  
🔒 **Ne jamais utiliser en production**  
🔐 Changer tous les mots de passe sur `api.codegrowthalive.com`

### Idempotence
✅ `python manage.py seed_demo` est sûr à relancer  
✅ `--reset` supprime puis recrée (sans danger)  
✅ Idempotent = pas de duplication

### Multi-établissement
🏢 L'API filtre automatiquement par établissement  
📌 Utilisez `X-School-ID` header pour changer  
👤 Les caissiers sont limités à leur caisse

### Documentation
📖 OpenAPI est la source de vérité  
📋 Les documents MD complètent OpenAPI  
🔄 Les schémas sont à jour avec l'API

---

## 🆘 Aide & Support

### Troubleshooting Courant

**Erreur 401 Unauthorized ?**
→ Token expiré ou invalide → Voir [API_QUICK_START.md](API_QUICK_START.md#authentification)

**Erreur 403 Forbidden ?**
→ Permissions insuffisantes → Vérifier le rôle de l'utilisateur

**Erreur 404 Not Found ?**
→ Endpoint n'existe pas → Vérifier l'URL dans [API_URLS_BY_MODULE.md](API_URLS_BY_MODULE.md)

**Rate limit dépassé ?**
→ Attendre quelques minutes → Voir [API_QUICK_START.md](API_QUICK_START.md#troubleshooting)

---

## 📋 Checklist d'Onboarding

- [ ] Lire [API_QUICK_START.md](API_QUICK_START.md)
- [ ] Installer et lancer le serveur local
- [ ] Générer seeddata avec `python manage.py seed_demo`
- [ ] Tester la connexion avec un compte
- [ ] Consulter [SEEDDATA_EXAMPLES.md](SEEDDATA_EXAMPLES.md) pour 10 exemples
- [ ] Lancer les tests avec `python manage.py test`
- [ ] Évaluer [API_QUICK_START.md#cas-dusage-courants](API_QUICK_START.md) pour votre cas d'usage
- [ ] Marquer [API_URLS_BY_MODULE.md](API_URLS_BY_MODULE.md) pour consultation rapide
- [ ] Vérifier votre compréhension en créant une petite ressource

---

## 🎓 Ressources d'Apprentissage

### Pour Comprendre l'Architecture
1. Lire [API_DOCUMENTATION.md](API_DOCUMENTATION.md) - conventions
2. Consulter [API_URLS_COMPLETE.md](API_URLS_COMPLETE.md) - structure globale
3. Examiner [DEMO_DATA.md](DEMO_DATA.md) - données

### Pour Développer
1. Consulter [API_QUICK_START.md](API_QUICK_START.md) - démarrage
2. Référencer [API_URLS_BY_MODULE.md](API_URLS_BY_MODULE.md) - trouver endpoints
3. Consulter [API_ENDPOINTS_DETAILS.md](API_ENDPOINTS_DETAILS.md) - schémas
4. Tester avec [SEEDDATA_EXAMPLES.md](SEEDDATA_EXAMPLES.md) - exemples

### Pour Valider
1. Lancer [SEEDDATA_TESTS.md](SEEDDATA_TESTS.md) - tests
2. Vérifier avec [SEEDDATA_TESTS.md#4-vérification-en-base-de-données](SEEDDATA_TESTS.md#4-vérification-en-base-de-données) - shell Django
3. Consulter checklist à la fin

---

## 📞 Contact

**GitHub :** https://github.com/DestinBir/CGA_Scholar  
**Production API :** https://api.codegrowthalive.com/api  
**Issues :** https://github.com/DestinBir/CGA_Scholar/issues

---

**Dernière mise à jour :** 2026-11-21  
**Version API :** Dynamique (consultez `/api/schema/`)  
**État :** ✅ Production

