# Test & Validation des Seeddata - CGA Scholar

## Guide Complet de Test

### Prérequis

```bash
cd /home/destin/Projets/CGA_Scholar

# Activer l'environnement virtuel
source env/bin/activate

# Installer les dépendances
pip install -r requirements.txt

# Migrations
python manage.py migrate
```

---

## 1. Génération des Données

### 1.1 Créer les Seeddata

```bash
# Première génération (idempotent)
python manage.py seed_demo
```

**Sortie attendue :**
```
Données de démonstration créées avec succès.
- École : École Démo CGA
- Année scolaire : 2026-2027
- 15 comptes utilisateurs créés/mis à jour
- 2 directions, 3 classes, 5 élèves
- 9 personnels (6 admin + 3 enseignants)
- 3 caisses, 15 dettes élèves, 20 sessions de présence
```

### 1.2 Réinitialiser les Données

```bash
# Supprimer et recréer complètement
python manage.py seed_demo --reset
```

---

## 2. Lancer les Tests

### 2.1 Tests Seeddata

```bash
# Tests spécifiques du seed
python manage.py test saas.tests_seed

# Output attendu :
# test_seed_idempotent ... ok
# test_seed_data_volume ... ok
# test_seed_all_passwords_correct ... ok
# test_staff_memberships ... ok
# test_student_enrollments ... ok
# test_fee_allocation_ratio ... ok
# test_seed_login ... ok
# test_seed_cashier_search ... ok
# test_seed_reset ... ok
# test_seed_no_name_collision ... ok
```

### 2.2 Tous les Tests

```bash
# Suite complète
python manage.py test

# Ou par application
python manage.py test academic
python manage.py test attendance
python manage.py test fees
python manage.py test treasury
python manage.py test payroll
python manage.py test saas
python manage.py test core
```

### 2.3 Tests Spécifiques

```bash
# Un test unique
python manage.py test saas.tests_seed.TestSeedDemoCommand.test_seed_idempotent

# Avec verbosité
python manage.py test --verbosity=2

# Avec couverture
coverage run --source='.' manage.py test
coverage report
coverage html
```

---

## 3. Validation Manuelle via API

### 3.1 Démarrer le serveur

```bash
# Terminal 1 : Lancer Django
python manage.py runserver

# Output :
# Starting development server at http://127.0.0.1:8000/
# Quit the server with CONTROL-C.
```

### 3.2 Test de Connexion

```bash
# Terminal 2 : Test API
export API_BASE_URL="http://localhost:8000/api"

# Connexion avec username
TOKEN=$(curl -s -X POST "$API_BASE_URL/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"username":"directeur","password":"password@2026"}' \
  | jq -r .access)

echo "Token: $TOKEN"

# Vérification du profil
curl -s "$API_BASE_URL/me/" \
  -H "Authorization: Bearer $TOKEN" | jq .
```

**Résultat attendu :**
```json
{
  "id": 2,
  "username": "directeur",
  "email": "directeur@cgascholar.local",
  "first_name": "Alice",
  "last_name": "Kabila",
  "role": "DIRECTOR",
  "is_active": true,
  "schools": [
    {
      "school": {
        "id": 1,
        "name": "École Démo CGA",
        "is_active": true
      },
      "is_primary": true
    }
  ]
}
```

### 3.3 Lister les Ressources

```bash
# Directions
curl -s "$API_BASE_URL/directions/" \
  -H "Authorization: Bearer $TOKEN" | jq .count
# Attendu : 2

# Classes
curl -s "$API_BASE_URL/classes/" \
  -H "Authorization: Bearer $TOKEN" | jq .count
# Attendu : 3

# Élèves
curl -s "$API_BASE_URL/students/" \
  -H "Authorization: Bearer $TOKEN" | jq .count
# Attendu : 5

# Dettes
curl -s "$API_BASE_URL/debts/" \
  -H "Authorization: Bearer $TOKEN" | jq .count
# Attendu : 15

# Sessions de présence
curl -s "$API_BASE_URL/attendance/sessions/" \
  -H "Authorization: Bearer $TOKEN" | jq .count
# Attendu : 20

# Personnel
curl -s "$API_BASE_URL/staff/" \
  -H "Authorization: Bearer $TOKEN" | jq .count
# Attendu : 9

# Transactions
curl -s "$API_BASE_URL/transactions/" \
  -H "Authorization: Bearer $TOKEN" | jq .count
# Attendu : 4

# Fiches de paie
curl -s "$API_BASE_URL/payslips/" \
  -H "Authorization: Bearer $TOKEN" | jq .count
# Attendu : 3
```

### 3.4 Vérifier les Élèves

```bash
curl -s "$API_BASE_URL/students/" \
  -H "Authorization: Bearer $TOKEN" | jq '.results[] | {matricule, first_name, last_name, email}'
```

**Résultat attendu :**
```json
{
  "matricule": "ELV-2026-00001",
  "first_name": "Emma",
  "last_name": "Nsimba",
  "email": "eleve1@cgascholar.local"
}
{
  "matricule": "ELV-2026-00002",
  "first_name": "David",
  "last_name": "Lukusa",
  "email": "eleve2@cgascholar.local"
}
```

### 3.5 Dashboard Super Admin

```bash
# Connexion avec admin
ADMIN_TOKEN=$(curl -s -X POST "$API_BASE_URL/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"password@2026"}' \
  | jq -r .access)

# Accéder au dashboard
curl -s "$API_BASE_URL/dashboard/super-admin/" \
  -H "Authorization: Bearer $ADMIN_TOKEN" | jq .
```

**Vérifier :**
- `schools.total` = 1
- `users.total` = 15
- `users.active` = 15
- `academic.students` = 5
- `academic.classes` = 3
- `academic.staff` = 9
- `attendance.sessions` = 20
- `fees.debts` = 15
- `payroll.payslips` = 3

### 3.6 Vérifier les Mots de Passe

```bash
# Test chaque compte
for user in admin promoteur directeur proviseur caissier caissier2 comptable enseignant1 enseignant2 enseignant3 eleve1 eleve2 eleve3 eleve4 eleve5; do
  echo "Test $user..."
  curl -s -X POST "$API_BASE_URL/auth/login/" \
    -H "Content-Type: application/json" \
    -d "{\"username\":\"$user\",\"password\":\"password@2026\"}" \
    | jq -r '.access' | grep -q "^eyJ" && echo "✓ $user OK" || echo "✗ $user FAILED"
done
```

**Résultat attendu :**
```
✓ admin OK
✓ promoteur OK
✓ directeur OK
✓ proviseur OK
✓ caissier OK
✓ caissier2 OK
✓ comptable OK
✓ enseignant1 OK
✓ enseignant2 OK
✓ enseignant3 OK
✓ eleve1 OK
✓ eleve2 OK
✓ eleve3 OK
✓ eleve4 OK
✓ eleve5 OK
```

### 3.7 Vérifier les Dettes

```bash
# Lister les dettes
curl -s "$API_BASE_URL/debts/" \
  -H "Authorization: Bearer $TOKEN" | jq '.results[] | {student_name, fee_item_name, amount, currency}'
```

**Résultat attendu :**
```json
{
  "student_name": "Emma Nsimba",
  "fee_item_name": "Frais de scolarité",
  "amount": "300.00",
  "currency": "USD"
}
```

### 3.8 Vérifier les Affectations Pédagogiques

```bash
# Lister les affectations
curl -s "$API_BASE_URL/assignments/" \
  -H "Authorization: Bearer $TOKEN" | jq '.results[] | {staff_name, class_name, subject}'
```

**Vérifier qu'il y a 5 affectations :**
```json
{
  "staff_name": "Jean Kanku",
  "class_name": "1re Primaire",
  "subject": null
}
```

---

## 4. Vérification en Base de Données

### 4.1 Shell Django

```bash
python manage.py shell
```

```python
from saas.models import User, School, SchoolYear
from academic.models import Direction, Class, Staff, Student, Assignment
from attendance.models import AttendanceSession, AttendanceLine
from fees.models import StudentDebt, FeeScale, Installment
from treasury.models import Transaction, CashBox, Allocation, ExchangeRate
from payroll.models import Payslip, SalaryContract

# Vérifier l'école
school = School.objects.get(name="École Démo CGA")
print(f"School: {school.name}, Active: {school.is_active}")

# Vérifier l'année scolaire
year = SchoolYear.objects.get(school=school, name="2026-2027")
print(f"Year: {year.name}, Active: {year.is_active}")

# Vérifier les directions
directions = Direction.objects.filter(school=school)
print(f"Directions: {directions.count()}")  # Attendu : 2

# Vérifier les classes
classes = Class.objects.filter(school=school)
print(f"Classes: {classes.count()}")  # Attendu : 3

# Vérifier les élèves
students = Student.objects.filter(school=school)
print(f"Students: {students.count()}")  # Attendu : 5

# Vérifier le personnel
staff = Staff.objects.filter(school=school)
print(f"Staff: {staff.count()}")  # Attendu : 9

# Vérifier les affectations
assignments = Assignment.objects.filter(school_year=year)
print(f"Assignments: {assignments.count()}")  # Attendu : 5

# Vérifier les sessions de présence
sessions = AttendanceSession.objects.filter(school_year=year)
print(f"Attendance sessions: {sessions.count()}")  # Attendu : 20

# Vérifier les lignes de présence
lines = AttendanceLine.objects.filter(session__school_year=year)
print(f"Attendance lines: {lines.count()}")  # Attendu : ~40

# Vérifier les dettes
debts = StudentDebt.objects.filter(school_year=year)
print(f"Debts: {debts.count()}")  # Attendu : 15

# Vérifier les barèmes
scales = FeeScale.objects.filter(school_year=year)
print(f"Fee scales: {scales.count()}")  # Attendu : 9

# Vérifier les échéances
installments = Installment.objects.filter(fee_scale__school_year=year)
print(f"Installments: {installments.count()}")  # Attendu : 27

# Vérifier les caisses
cash_boxes = CashBox.objects.filter(school=school)
print(f"Cash boxes: {cash_boxes.count()}")  # Attendu : 2

# Vérifier les transactions
transactions = Transaction.objects.filter(cash_box__school=school)
print(f"Transactions: {transactions.count()}")  # Attendu : 4

# Vérifier les affectations financières
allocations = Allocation.objects.filter(school=school)
print(f"Allocations: {allocations.count()}")  # Attendu : 4

# Vérifier les taux de change
rates = ExchangeRate.objects.filter(school=school)
print(f"Exchange rates: {rates.count()}")  # Attendu : 1

# Vérifier les contrats de paie
contracts = SalaryContract.objects.filter(school=school)
print(f"Salary contracts: {contracts.count()}")  # Attendu : 3

# Vérifier les fiches de paie
payslips = Payslip.objects.filter(school_year=year)
print(f"Payslips: {payslips.count()}")  # Attendu : 3

# Afficher les utilisateurs
users = User.objects.filter(username__in=[
    'admin', 'promoteur', 'directeur', 'proviseur', 'caissier', 'caissier2',
    'comptable', 'enseignant1', 'enseignant2', 'enseignant3',
    'eleve1', 'eleve2', 'eleve3', 'eleve4', 'eleve5'
])
print(f"Demo users: {users.count()}")  # Attendu : 15
for u in users:
    print(f"  - {u.username}: {u.email}, Active: {u.is_active}")

# Vérifier tous les mots de passe
all_ok = True
for u in users:
    if not u.check_password('password@2026'):
        print(f"✗ Mot de passe incorrect pour {u.username}")
        all_ok = False
if all_ok:
    print("✓ Tous les mots de passe sont corrects")

exit()
```

---

## 5. Checklist de Validation Complète

- [ ] Seeddata générées sans erreurs
- [ ] 15 comptes utilisateurs créés
- [ ] Tous les comptes avec `password@2026`
- [ ] 1 école "École Démo CGA" active
- [ ] 1 année "2026-2027" active
- [ ] 2 directions (PRIMARY, SECONDARY)
- [ ] 3 classes réparties dans les directions
- [ ] 5 élèves répartis dans les classes
- [ ] 9 personnels (6 admin + 3 enseignants)
- [ ] 5 affectations pédagogiques
- [ ] 3 rubriques de frais
- [ ] 9 barèmes (3 rubriques × 3 classes)
- [ ] 27 échéances (3 par barème)
- [ ] 15 dettes élèves
- [ ] 2 caisses (Primaire, Secondaire)
- [ ] 4 transactions
- [ ] 1 règle d'affectation 60/40
- [ ] 4 affectations financières
- [ ] 1 taux de change USD→CDF=2800
- [ ] 3 contrats de salaire
- [ ] 3 fiches de paie en brouillon
- [ ] 20 sessions de présence
- [ ] ~40 lignes de présence
- [ ] Connexion avec username OK
- [ ] Connexion avec email OK
- [ ] Dashboard super admin accessible
- [ ] Pagination fonctionne
- [ ] Filtres de recherche fonctionnent
- [ ] Authentification JWT fonctionne
- [ ] Réponses en JSON format correct

---

## 6. Dépannage

### Problème : "Données de démo déjà existantes"

```bash
# Solution 1 : Reset
python manage.py seed_demo --reset

# Solution 2 : Supprimer manuellement
python manage.py shell
from saas.models import School
school = School.objects.filter(name="École Démo CGA").first()
if school:
    school.delete()
exit()
python manage.py seed_demo
```

### Problème : Import PostgreSQL vs SQLite

```bash
# Si la base est PostgreSQL, vérifier la connexion
python manage.py dbshell

# Pour SQLite
sqlite3 db.sqlite3
.tables
```

### Problème : Token JWT invalide

```bash
# Vérifier la clé secrète dans settings.py
python manage.py shell
from django.conf import settings
print(settings.SECRET_KEY)
```

---

## 7. Notes Importantes

✅ **Idempotence :** Lancer `seed_demo` plusieurs fois n'est pas destructif  
✅ **Isolation :** Toutes les données sont filtrées par établissement  
✅ **Sécurité :** `password@2026` est public pour démo uniquement  
✅ **Production :** Ne jamais utiliser sur `api.codegrowthalive.com`  
✅ **Tests :** Les 10 tests du seed couvrent tous les scénarios  

