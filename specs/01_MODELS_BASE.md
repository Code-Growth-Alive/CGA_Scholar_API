# Specs — Modèles de Base

## 1. School (École)

| Champ          | Type         | Contraintes                  | Description                        |
|----------------|--------------|------------------------------|------------------------------------|
| id             | BigAutoField | PK                           | Identifiant unique                 |
| name           | CharField    | max_length=255, unique       | Nom de l'école                     |
| address        | TextField    | blank                        | Adresse physique                   |
| phone          | CharField    | max_length=20, blank         | Téléphone                          |
| email          | EmailField   | blank                        | Email officiel                     |
| logo           | ImageField   | upload_to='schools/logos/', blank | Logo de l'école                |
| school_type    | CharField    | choices, max_length=20       | maternelle / primaire / secondaire / combine |
| created_at     | DateTimeField| auto_now_add                 | Date de création                   |
| updated_at     | DateTimeField| auto_now                     | Dernière mise à jour               |
| is_active      | BooleanField | default=True                 | École active                       |

**Contraintes :**
- `unique_together = ['name']`

**Règles métier :**
- Une école de type "combine" contient primaire + secondaire + maternelle (sous-forme de sections) un autre école ne peut pas avoir de sections et donc une table à part entière pour la section
- Le logo s'affiche sur tous les reçus générés

---

## 2. SchoolYear (Année Scolaire)

| Champ        | Type         | Contraintes      | Description                    |
|--------------|--------------|------------------|--------------------------------|
| id           | BigAutoField | PK               | Identifiant unique             |
| school       | ForeignKey   | -> School, PROTECT | École associée              |
| name         | CharField    | max_length=50    | Ex: "2024-2025"                |
| start_date   | DateField    |                  | Début de l'année scolaire      |
| end_date     | DateField    |                  | Fin de l'année scolaire        |
| is_active    | BooleanField | default=False    | Année en cours                 |
| created_at   | DateTimeField| auto_now_add     |                                |

**Contraintes :**
- `unique_together = ['school', 'name']`
- Une seule année scolaire active par école

**Règles métier :**
- `is_active=True` uniquement pour l'année en cours
- Les données (élèves, présences) sont liées à l'année scolaire

---

## 3. Class (Classe / Promotion)

| Champ        | Type         | Contraintes        | Description                     |
|--------------|--------------|--------------------|---------------------------------|
| id           | BigAutoField | PK                 |                                 |
| school_year  | ForeignKey   | -> SchoolYear, PROTECT | Année scolaire              |
| name         | CharField    | max_length=50      | Ex: "6ème Primaire", "Terminal C" |
| level        | CharField    | max_length=50, blank | Niveau (optionnel)            |
| section      | CharField    | max_length=10, blank | Section (A, B, C)            |
| school_type  | CharField    | choices            | primaire / secondaire           |
| created_at   | DateTimeField| auto_now_add       |                                 |

**Contraintes :**
- `unique_together = ['school_year', 'name']`

**Règles métier :**
- Une classe appartient à une seule année scolaire
- `school_type` doit correspondre au type de l'école parente

---

## 4. User (Utilisateur)

Utilise le modèle User personnalisé de Django.

| Champ         | Type           | Contraintes              | Description              |
|---------------|----------------|--------------------------|--------------------------|
| id            | BigAutoField   | PK                       |                          |
| email         | EmailField     | unique                   | Login principal          |
| first_name    | CharField      | max_length=150           |                          |
| last_name     | CharField      | max_length=150           |                          |
| role          | CharField      | choices, max_length=20   | Voir matrice rôles       |
| school        | ForeignKey     | -> School, SET_NULL, null | École assignée          |
| phone         | CharField      | max_length=20, blank     |                          |
| is_active     | BooleanField   | default=True             |                          |
| created_at    | DateTimeField  | auto_now_add             |                          |

**CHOICES pour `role` :**
```python
ROLE_CHOICES = [
    ('promoteur', 'Promoteur'),
    ('directeur', 'Directeur'),
    ('proviseur', 'Proviseur'),
    ('caissier_primaire', 'Caissier Primaire'),
    ('caissier_secondaire', 'Caissier Secondaire'),
    ('enseignant', 'Enseignant'),
]
```

**Règles métier :**
- Login par email + mot de passe
- Un caissier est lié à une caisse spécifique (primaire OU secondaire)
- Les permissions sont définies par le rôle (voir specs/04_PERMISSIONS.md)

---

## 5. Teacher (Enseignant)

| Champ        | Type         | Contraintes          | Description                |
|--------------|--------------|----------------------|----------------------------|
| id           | BigAutoField | PK                   |                            |
| user         | OneToOneField| -> User, PROTECT     | Lien vers l'utilisateur    |
| matricule    | CharField    | max_length=50, unique| Matricule unique           |
| phone        | CharField    | max_length=20, blank | Téléphone                  |
| school       | ForeignKey   | -> School, PROTECT   | École d'affectation        |
| hire_date    | DateField    | blank                | Date d'embauche            |
| is_active    | BooleanField | default=True         |                            |
| created_at   | DateTimeField| auto_now_add         |                            |

**Règles métier :**
- Un enseignant est toujours lié à un User avec `role='enseignant'`
- Le matricule est généré automatiquement (format: `ENS-YYYY-NNN`)

---

## 6. TeacherAssignment (Affectation Enseignant ↔ Classe)

| Champ        | Type         | Contraintes           | Description               |
|--------------|--------------|-----------------------|---------------------------|
| id           | BigAutoField | PK                    |                           |
| teacher      | ForeignKey   | -> Teacher, PROTECT   | Enseignant                |
| school_class | ForeignKey   | -> Class, PROTECT     | Classe assignée           |
| subject      | CharField    | max_length=100, blank | Matière enseignée         |
| school_year  | ForeignKey   | -> SchoolYear, PROTECT| Année scolaire            |

**Contraintes :**
- `unique_together = ['teacher', 'school_class', 'school_year']`

**Règles métier :**
- Un enseignant peut avoir plusieurs classes dans la même année
- L'affectation est nécessaire pour que l'enseignant apparaisse dans la liste de présence

---

## 7. Student (Élève)

| Champ         | Type         | Contraintes            | Description               |
|---------------|--------------|------------------------|---------------------------|
| id            | BigAutoField | PK                     |                           |
| matricule     | CharField    | max_length=50, unique  | Matricule unique          |
| first_name    | CharField    | max_length=150         | Prénom                    |
| last_name     | CharField    | max_length=150         | Nom                       |
| date_of_birth | DateField    | blank                  | Date de naissance         |
| gender        | CharField    | choices, max_length=1  | M / F                     |
| parent_name   | CharField    | max_length=255         | Nom du parent/tuteur      |
| parent_phone  | CharField    | max_length=20          | Téléphone parent          |
| school        | ForeignKey   | -> School, PROTECT     | École                     |
| photo         | ImageField   | upload_to='students/', blank | Photo profil          |
| is_active     | BooleanField | default=True           |                           |
| created_at    | DateTimeField| auto_now_add           |                           |

**Règles métier :**
- Le matricule est généré automatiquement (format: `ELV-YYYY-NNN`)
- Un élève est rattaché à une école, puis à une classe via StudentClass

---

## 8. StudentClass (Affectation Élève ↔ Classe)

| Champ        | Type         | Contraintes           | Description               |
|--------------|--------------|-----------------------|---------------------------|
| id           | BigAutoField | PK                    |                           |
| student      | ForeignKey   | -> Student, PROTECT   | Élève                     |
| school_class | ForeignKey   | -> Class, PROTECT     | Classe                    |
| school_year  | ForeignKey   | -> SchoolYear, PROTECT| Année scolaire            |
| enrolled_at  | DateTimeField| auto_now_add          | Date d'inscription        |

**Contraintes :**
- `unique_together = ['student', 'school_year']` → un élève = 1 classe par année

**Règles métier :**
- Un élève ne peut être dans qu'une seule classe par année scolaire
- L'inscription est liée à l'année scolaire active

---

## 9. CashRegister (Caisse)

| Champ        | Type         | Contraintes           | Description               |
|--------------|--------------|-----------------------|---------------------------|
| id           | BigAutoField | PK                    |                           |
| name         | CharField    | max_length=100        | Ex: "Caisse Primaire"     |
| school       | ForeignKey   | -> School, PROTECT    | École                     |
| cashier      | ForeignKey   | -> User, SET_NULL, null| Caissier assigné         |
| school_type  | CharField    | choices               | primaire / secondaire     |
| is_active    | BooleanField | default=True          |                           |
| created_at   | DateTimeField| auto_now_add          |                           |

**Contraintes :**
- `unique_together = ['school', 'school_type']` → 1 caisse primaire + 1 secondaire max par école

**Règles métier :**
- Une école "combine" a 2 caisses (primaire + secondaire)
- Un caissier ne gère qu'UNE seule caisse
- Le solde est calculé dynamiquement (entrées - sorties)
