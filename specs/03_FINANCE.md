# Specs — Module 2 : Gestion Financière & Multi-Caisses

## Objectif
Offrir une traçabilité complète des flux financiers (entrées/sorties) avec séparation stricte des caisses primaire et secondaire.

---

## 1. Modèles

### 1.1 CashRegisterBalance (Mouvement de Caisse)

| Champ        | Type         | Contraintes               | Description                  |
|--------------|--------------|---------------------------|------------------------------|
| id           | BigAutoField | PK                        |                              |
| cash_register| ForeignKey   | -> CashRegister, PROTECT  | Caisse concernée             |
| balance_date | DateField    |                           | Date du mouvement            |
| opening      | DecimalField | max_digits=15, dec_places=2 | Montant d'ouverture        |
| closing      | DecimalField | max_digits=15, dec_places=2, null | Montant de fermeture    |
| created_at   | DateTimeField| auto_now_add              |                              |

**Règles métier :**
- Un seul relevé par caisse par jour
- Le solde calculé = opening + total_entrées - total_sorties

---

### 1.2 StudentPayment (Paiement Frais Scolaires)

| Champ         | Type         | Contraintes                | Description                   |
|---------------|--------------|----------------------------|-------------------------------|
| id            | BigAutoField | PK                         |                               |
| receipt_number| CharField    | max_length=50, unique      | Numéro auto: `REC-YYYY-NNN`   |
| student       | ForeignKey   | -> Student, PROTECT        | Élève payeur                   |
| school_class  | ForeignKey   | -> Class, PROTECT          | Classe de l'élève              |
| amount        | DecimalField | max_digits=10, dec_places=2 | Montant versé                |
| payment_date  | DateField    |                            | Date du paiement               |
| payment_method| CharField    | choices, max_length=20     | cash / mobile_money / bank     |
| motif         | CharField    | max_length=255             | Motif: "Frais scolaire T1"     |
| cash_register | ForeignKey   | -> CashRegister, PROTECT   | Caisse réceptrice              |
| recorded_by   | ForeignKey   | -> User, PROTECT           | Caissier qui enregistre        |
| notes         | TextField    | blank                      | Observations                   |
| created_at    | DateTimeField| auto_now_add               |                               |

**CHOICES pour `payment_method` :**
```python
PAYMENT_METHODS = [
    ('cash', 'Espèces'),
    ('mobile_money', 'Mobile Money'),
    ('bank', 'Virement Bancaire'),
]
```

**Règles métier :**
- Le numéro de reçu est auto-généré et unique
- Le paiement est toujours lié à une caisse (primaire OU secondaire)
- Le montant ne peut pas être négatif

---

### 1.3 OtherEntry (Autres Entrées de Fonds)

| Champ         | Type         | Contraintes                | Description                   |
|---------------|--------------|----------------------------|-------------------------------|
| id            | BigAutoField | PK                         |                               |
| receipt_number| CharField    | max_length=50, unique      | Numéro auto: `ENT-YYYY-NNN`   |
| amount        | DecimalField | max_digits=15, dec_places=2 | Montant reçu                |
| entry_date    | DateField    |                            | Date de l'entrée               |
| source_name   | CharField    | max_length=255             | Tiers / Entreprise / Partenaire|
| source_type   | CharField    | choices, max_length=20     | entreprise / subvention / partenaire / autre |
| motif         | CharField    | max_length=255             | Motif détaillé                 |
| cash_register | ForeignKey   | -> CashRegister, PROTECT   | Caisse réceptrice              |
| recorded_by   | ForeignKey   | -> User, PROTECT           | Caissier                       |
| notes         | TextField    | blank                      |                                |
| created_at    | DateTimeField| auto_now_add               |                                |

---

### 1.4 Expense (Sortie de Fonds)

| Champ         | Type         | Contraintes                | Description                   |
|---------------|--------------|----------------------------|-------------------------------|
| id            | BigAutoField | PK                         |                               |
| expense_number| CharField    | max_length=50, unique      | Numéro auto: `DEP-YYYY-NNN`   |
| amount        | DecimalField | max_digits=15, dec_places=2 | Montant dépensé             |
| expense_date  | DateField    |                            | Date de la sortie              |
| beneficiary   | CharField    | max_length=255             | Bénéficiaire / Fournisseur    |
| category      | CharField    | choices, max_length=50     | fournitures / maintenance / salaire / autre |
| motif         | CharField    | max_length=255             | Motif obligatoire              |
| cash_register | ForeignKey   | -> CashRegister, PROTECT   | Caisse source                 |
| recorded_by   | ForeignKey   | -> User, PROTECT           | Caissier                       |
| notes         | TextField    | blank                      |                                |
| created_at    | DateTimeField| auto_now_add               |                                |

**CHOICES pour `category` :**
```python
EXPENSE_CATEGORIES = [
    ('fournitures', 'Fournitures'),
    ('maintenance', 'Maintenance'),
    ('salaire', 'Salaires'),
    ('charge', 'Charges'),
    ('autre', 'Autre'),
]
```

---

## 2. Fonctionnalités

### 2.1 Architecture Multi-Caisses

**Principe :**
```
École "Institut Lumière" (Combine)
├── Caisse Primaire (Caissier: Marie)
│   ├── Entrées: Paiements élèves primaire + Autres entrées
│   └── Sorties: Dépenses primaire
└── Caisse Secondaire (Caissier: Pierre)
    ├── Entrées: Paiements élèves secondaire + Autres entrées
    └── Sorties: Dépenses secondaire
```

**Règles :**
- Un élève primaire paie dans la caisse primaire
- Un élève secondaire paie dans la caisse secondaire
- Les caisses sont strictement séparées
- Le solde de chaque caisse est calculé indépendamment

### 2.2 Paiement des Frais Scolaires

**Workflow :**
```
1. Caissier sélectionne la classe de l'élève
2. Caissier sélectionne l'élève (autocomplete par nom/matricule)
3. Système affiche: Montant total dû / Déjà payé / Restant
4. Caissier saisit le montant versé
5. Validation → Génération du reçu
6. Impression du reçu
```

**Reçu généré :**
```
┌─────────────────────────────────────────────────────┐
│              [LOGO ÉCOLE]                            │
│         INSTITUT LUMIÈRE DE BUKAVU                   │
│         République Démocratique du Congo             │
│                                                     │
│              REÇU DE PAIEMENT                        │
│         N°: REC-2026-0001                           │
├─────────────────────────────────────────────────────┤
│ Élève: KABONGO Jean-Pierre                          │
│ Classe: 6ème Primaire A                             │
│ Matricule: ELV-2026-042                             │
│                                                     │
│ Motif: Frais scolaire Trimestre 1                   │
│ Date: 20/08/2026                                    │
│                                                     │
│ Montant versé: 150.000 FC                           │
│ (Cent cinquante mille francs congolais)             │
│                                                     │
│ Solde précédent: 100.000 FC                         │
│ Total payé: 250.000 FC                              │
│ Restant: 50.000 FC                                  │
├─────────────────────────────────────────────────────┤
│                    [CAISSE]                          │
│                  [SIGNATURE]                         │
│                                                     │
│ Caissier: Marie Lukusa                              │
└─────────────────────────────────────────────────────┘
```

### 2.3 Autres Entrées de Fonds

**Workflow :**
```
1. Caissier saisit les détails de l'entrée
2. Sélectionne la caisse (primaire/secondaire)
3. Validation → Génération du Bon d'entrée
4. Impression du bon
```

### 2.4 Sorties de Fonds

**Workflow :**
```
1. Caissier saisit les détails de la sortie
2. Sélectionne la caisse source
3. Validation → Génération du Bon de sortie
4. Impression du bon
```

### 2.5 Suivi de Solvabilité

**Données affichées :**
```
┌───────────────────────────────────────────────────────────────┐
│ ÉTAT DE SOLVABILITÉ — Année 2026-2027                        │
├──────┬──────────────────┬──────────┬──────────┬──────────────┤
│ Cl.  │ Élève            │ Total Dû │ Payé     │ Statut       │
├──────┼──────────────────┼──────────┼──────────┼──────────────┤
│ 6èmeA│ KABONGO J.       │ 300.000  │ 300.000  │ ✅ Payé      │
│ 6èmeA│ MUTOMBO P.       │ 300.000  │ 150.000  │ ⚠️ Partiel   │
│ 6èmeB│ TSHISEKEDI M.    │ 300.000  │ 0        │ ❌ Non payé  │
└──────┴──────────────────┴──────────┴──────────┴──────────────┘
```

**Filtres :**
- Par classe
- Par statut (payé / partiel / non payé)
- Par période de paiement
- Par montant

**Calcul :**
- `total_dû` = Tarif fixé par l'année scolaire (à configurer)
- `total_payé` = Somme des `StudentPayment` pour l'élève
- `reste` = total_dû - total_payé
- `statut` = Payé (reste=0) / Partiel (0 < reste < total_dû) / Non payé (reste = total_dû)

### 2.6 Dashboard Financier

**Indicateurs :**
- Total entrées du jour / semaine / mois
- Total sorties du jour / semaine / mois
- Solde actuel de chaque caisse
- Nombre d'élèves en règle / partiel / en défaut
- Graphique des entrées vs sorties

---

## 3. API Endpoints

### Paiements
| Méthode | Endpoint                                    | Description              | Rôle requis         |
|---------|---------------------------------------------|--------------------------|---------------------|
| POST    | `/api/finance/payments/`                    | Enregistrer un paiement  | Caissier            |
| GET     | `/api/finance/payments/`                    | Lister les paiements     | Caissier+           |
| GET     | `/api/finance/payments/{id}/`               | Détail d'un paiement     | Caissier+           |
| GET     | `/api/finance/payments/{id}/receipt/`       | Générer le reçu PDF      | Caissier+           |
| GET     | `/api/finance/solvency/`                    | État de solvabilité      | Directeur+          |

### Autres entrées
| Méthode | Endpoint                                    | Description              | Rôle requis         |
|---------|---------------------------------------------|--------------------------|---------------------|
| POST    | `/api/finance/entries/`                     | Enregistrer une entrée   | Caissier            |
| GET     | `/api/finance/entries/`                     | Lister les entrées       | Caissier+           |
| GET     | `/api/finance/entries/{id}/receipt/`        | Bon d'entrée PDF         | Caissier+           |

### Sorties
| Méthode | Endpoint                                    | Description              | Rôle requis         |
|---------|---------------------------------------------|--------------------------|---------------------|
| POST    | `/api/finance/expenses/`                    | Enregistrer une sortie   | Caissier            |
| GET     | `/api/finance/expenses/`                    | Lister les sorties       | Caissier+           |
| GET     | `/api/finance/expenses/{id}/receipt/`       | Bon de sortie PDF        | Caissier+           |

### Rapports
| Méthode | Endpoint                                    | Description              | Rôle requis         |
|---------|---------------------------------------------|--------------------------|---------------------|
| GET     | `/api/finance/reports/dashboard/`           | Dashboard financier      | Directeur+          |
| GET     | `/api/finance/reports/cashflow/`            | Flux de trésorerie       | Directeur+          |
| GET     | `/api/finance/reports/balance/{caisse_id}/` | Solde d'une caisse       | Directeur+          |

---

## 4. Matrice d'accès financière

| Rôle       | Paiements | Entrées | Sorties | Rapports | Solvabilité |
|------------|-----------|---------|---------|----------|-------------|
| Caissier   | ✅ CRUD    | ✅ CRUD  | ✅ CRUD  | ❌        | ❌           |
| Proviseur  | ❌         | ❌       | ❌       | ✅ Lecture| ✅ Lecture   |
| Directeur  | ✅ Lecture | ✅ Lecture| ✅ Lecture| ✅       | ✅           |
| Promoteur  | ✅ Lecture | ✅ Lecture| ✅ Lecture| ✅       | ✅           |

**Note :** Le caissier ne voit QUE les transactions de SA caisse.

---

## 5. Cas limites

1. **Paiement supérieur au reste** → Autorisé (avance) mais warning affiché
2. **Caisse fermée** → Aucune transaction possible
3. **Double saisie** → Rejet (receipt_number unique)
4. **Caisse sans caissier** → Les transactions sont bloquées
5. **Annulation de paiement** → Non autorisé (créer un avoir à la place)
