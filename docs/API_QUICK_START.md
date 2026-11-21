# Quick Start - API CGA Scholar

## 🚀 Démarrage Rapide

### Installation & Setup

```bash
# 1. Cloner le repo
git clone https://github.com/DestinBir/CGA_Scholar.git
cd CGA_Scholar

# 2. Activer l'environnement virtuel
python -m venv env
source env/bin/activate  # ou env\Scripts\activate sur Windows

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Migrations
python manage.py migrate

# 5. Générer les données de démo
python manage.py seed_demo

# 6. Lancer le serveur
python manage.py runserver
```

### Accès à l'API

| Élément | URL |
|---------|-----|
| **API de base** | `http://localhost:8000/api` |
| **Swagger UI** | `http://localhost:8000/api/docs/` |
| **OpenAPI Schema** | `http://localhost:8000/api/schema/` |
| **ReDoc** | `http://localhost:8000/api/redoc/` |
| **Admin Django** | `http://localhost:8000/admin/` |

---

## 🔑 Authentification

### 1. Se connecter

```bash
curl -X POST "http://localhost:8000/api/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "directeur",
    "password": "password@2026"
  }'
```

**Réponse :**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "...",
  "user": { ... }
}
```

### 2. Utiliser le token

```bash
export TOKEN="eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."

curl "http://localhost:8000/api/me/" \
  -H "Authorization: Bearer $TOKEN"
```

### 3. Comptes disponibles

**Admin :** `admin` / `password@2026`  
**Directeur :** `directeur` / `password@2026`  
**Caissier :** `caissier` / `password@2026`  
**Élève :** `eleve1` / `password@2026`  

👉 **15 comptes disponibles** - voir [`SEEDDATA_EXAMPLES.md`](SEEDDATA_EXAMPLES.md)

---

## 📚 Ressources Principales

### GET /api/directions/
Lister les directions (Primaire, Secondaire, etc.)

```bash
curl "$API_BASE_URL/directions/" \
  -H "Authorization: Bearer $TOKEN" | jq .
```

### GET /api/classes/
Lister les classes

```bash
curl "$API_BASE_URL/classes/" \
  -H "Authorization: Bearer $TOKEN" | jq .
```

### GET /api/students/
Lister les élèves (5 dans la démo)

```bash
curl "$API_BASE_URL/students/" \
  -H "Authorization: Bearer $TOKEN" | jq '.results[] | {matricule, first_name, last_name}'
```

### GET /api/debts/
Lister les dettes impayées (15 dans la démo)

```bash
curl "$API_BASE_URL/debts/?outstanding=true" \
  -H "Authorization: Bearer $TOKEN" | jq .
```

### GET /api/transactions/
Lister les transactions de trésorerie

```bash
curl "$API_BASE_URL/transactions/" \
  -H "Authorization: Bearer $TOKEN" | jq .
```

### GET /api/attendance/sessions/
Lister les sessions de présence (20 dans la démo)

```bash
curl "$API_BASE_URL/attendance/sessions/" \
  -H "Authorization: Bearer $TOKEN" | jq '.count'
```

### GET /api/attendance/reports/
Rapport de présence groupé

```bash
curl "$API_BASE_URL/attendance/reports/?group_by=week" \
  -H "Authorization: Bearer $TOKEN" | jq .
```

### GET /api/payslips/
Lister les fiches de paie (3 dans la démo)

```bash
curl "$API_BASE_URL/payslips/" \
  -H "Authorization: Bearer $TOKEN" | jq .
```

---

## 🎯 Cas d'Usage Courants

### 1. Afficher les élèves d'une classe

```bash
# Obtenir l'ID de la classe
CLASS_ID=$(curl -s "$API_BASE_URL/classes/" \
  -H "Authorization: Bearer $TOKEN" | jq '.results[0].id')

# Lister les élèves de cette classe
curl "$API_BASE_URL/student-class-histories/?school_class=$CLASS_ID" \
  -H "Authorization: Bearer $TOKEN" | jq '.results[] | {student_name, class_name}'
```

### 2. Afficher les dettes d'un élève

```bash
STUDENT_ID=1

curl "$API_BASE_URL/debts/?student=$STUDENT_ID&outstanding=true" \
  -H "Authorization: Bearer $TOKEN" | jq '.results[] | {fee_item_name, amount, outstanding_amount}'
```

### 3. Enregistrer une présence

```bash
SESSION_ID=1
STUDENT_ID=1

curl -X POST "$API_BASE_URL/attendance/lines/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"session\": $SESSION_ID,
    \"student\": $STUDENT_ID,
    \"status\": \"PRESENT\"
  }"
```

### 4. Enregistrer un paiement

```bash
CASH_BOX_ID=1

curl -X POST "$API_BASE_URL/transactions/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"cash_box\": $CASH_BOX_ID,
    \"transaction_type\": \"INCOME\",
    \"reference\": \"PAY-MANUAL-001\",
    \"description\": \"Paiement Frais de scolarité Emma Nsimba\",
    \"amount\": \"300.00\",
    \"currency\": \"USD\"
  }"
```

### 5. Dashboard administrateur

```bash
# Connexion avec 'admin'
ADMIN_TOKEN=$(curl -s -X POST "$API_BASE_URL/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"password@2026"}' | jq -r .access)

# Accéder au dashboard
curl "$API_BASE_URL/dashboard/super-admin/" \
  -H "Authorization: Bearer $ADMIN_TOKEN" | jq .
```

---

## 📖 Documentation Complète

| Document | Contenu |
|----------|---------|
| **[`API_URLS_COMPLETE.md`](API_URLS_COMPLETE.md)** | 📌 Catalogue complet de tous les endpoints |
| **[`API_ENDPOINTS_DETAILS.md`](API_ENDPOINTS_DETAILS.md)** | 📝 Détails des endpoints avec schémas |
| **[`SEEDDATA_EXAMPLES.md`](SEEDDATA_EXAMPLES.md)** | 🗂️ Données de démo et exemples |
| **[`SEEDDATA_TESTS.md`](SEEDDATA_TESTS.md)** | ✅ Guide de test et validation |
| **[`API_DOCUMENTATION.md`](API_DOCUMENTATION.md)** | 📚 Documentation générale |
| **[`DEMO_DATA.md`](DEMO_DATA.md)** | 📊 Détails complets des seeddata |

---

## 🧪 Tests

```bash
# Lancer les tests du seed
python manage.py test saas.tests_seed

# Tous les tests
python manage.py test

# Tests avec couverture
coverage run --source='.' manage.py test
coverage report
coverage html
```

---

## 🔗 Ressources Externes

- **Production API :** https://api.codegrowthalive.com/api
- **Production Swagger :** https://api.codegrowthalive.com/api/docs/
- **GitHub :** https://github.com/DestinBir/CGA_Scholar

---

## 💡 Conseils

✅ **Utilisez Swagger UI** pour explorer l'API interactivement  
✅ **Copiez les tokens** pour tester plusieurs endpoints  
✅ **Lisez les schémas OpenAPI** pour les types de données  
✅ **Utilisez `jq`** pour formater les réponses JSON  
✅ **Paginez** avec `?page=1&page_size=10` pour les listes longues  

---

## ⚠️ Points Importants

🔐 **Sécurité :**
- `password@2026` est public **pour démo uniquement**
- Ne jamais utiliser sur production
- Changer tous les mots de passe en production

🏫 **Multi-établissement :**
- L'API filtre automatiquement par établissement
- Utilisez `X-School-ID` header pour changer d'établissement
- Les caissiers sont limités à leur caisse

📋 **Données :**
- Le seed est **idempotent** (sans danger de relancer)
- `--reset` supprime les données avant recréer
- 15 comptes, 5 élèves, 20 sessions de présence, 15 dettes

---

## 🆘 Troubleshooting

**Erreur 401 Unauthorized ?**
```bash
# Vérifier le token
curl "$API_BASE_URL/me/" -H "Authorization: Bearer $TOKEN"
```

**Erreur 403 Forbidden ?**
```bash
# Vérifier les permissions (contactez un admin)
# Ou sélectionnez le bon établissement
curl "$API_BASE_URL/me/" -H "Authorization: Bearer $TOKEN" | jq .schools
```

**Rate limit dépassé ?**
```bash
# Attendre quelques minutes
# Contactez l'admin pour augmenter les limites
```

---

**Besoin d'aide ?** Consultez la [documentation complète](API_DOCUMENTATION.md)

