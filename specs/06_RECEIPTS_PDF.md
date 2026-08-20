# Specs — Reçus & Impression PDF

## 1. Types de documents

### 1.1 Reçu de Paiement (StudentPayment)

**Numérotation :** `REC-YYYY-NNN` (ex: REC-2026-0001)
- YYYY = année du paiement
- NNN = numéro séquentiel (remise à zéro chaque année)

**Contenu du reçu :**
```
┌─────────────────────────────────────────────────────────┐
│                   [LOGO ÉCOLE]                           │
│          NOM DE L'ÉCOLE (raison sociale)                │
│          Adresse, Téléphone                             │
│          République Démocratique du Congo               │
│                                                         │
│                   REÇU DE PAIEMENT                      │
│              N°: REC-2026-0001                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Élève:      KABONGO Jean-Pierre                        │
│  Matricule:  ELV-2026-042                               │
│  Classe:     6ème Primaire A                            │
│  Année:      2026-2027                                  │
│                                                         │
│  Date:       20 août 2026                               │
│  Motif:      Frais scolaire - Trimestre 1               │
│  Mode:       Espèces                                    │
│                                                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │  Montant versé:    150.000 FC                   │    │
│  │  (Cent cinquante mille francs congolais)        │    │
│  └─────────────────────────────────────────────────┘    │
│                                                         │
│  Solde précédent:   100.000 FC                          │
│  Total payé:        250.000 FC                          │
│  Restant:            50.000 FC                          │
│                                                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Émis par:   Marie Lukusa (Caissier)                    │
│  Date émission: 20/08/2026 à 10h30                      │
│                                                         │
│          [CAISSE]              [SIGNATURE]               │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

### 1.2 Bon d'Entrée de Caisse (OtherEntry)

**Numérotation :** `ENT-YYYY-NNN`

**Contenu :**
```
┌─────────────────────────────────────────────────────────┐
│                   [LOGO ÉCOLE]                           │
│          NOM DE L'ÉCOLE                                 │
│                                                         │
│                BON D'ENTRÉE DE CAISSE                   │
│               N°: ENT-2026-0001                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Date:           20 août 2026                           │
│  Caisse:         Caisse Secondaire                      │
│                                                         │
│  Source:         Entreprise ABC                          │
│  Type:           Subvention                             │
│  Motif:          Don pour matériel informatique          │
│                                                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │  Montant reçu:  500.000 FC                      │    │
│  │  (Cinq cent mille francs congolais)             │    │
│  └─────────────────────────────────────────────────┘    │
│                                                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Reçu par:      Pierre Mushagalusa (Caissier)           │
│  Date:          20/08/2026 à 14h00                      │
│                                                         │
│          [CAISSE]              [SIGNATURE]               │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

### 1.3 Bon de Sortie de Caisse (Expense)

**Numérotation :** `DEP-YYYY-NNN`

**Contenu :**
```
┌─────────────────────────────────────────────────────────┐
│                   [LOGO ÉCOLE]                           │
│          NOM DE L'ÉCOLE                                 │
│                                                         │
│                 BON DE SORTIE DE CAISSE                  │
│                N°: DEP-2026-0001                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Date:           20 août 2026                           │
│  Caisse:         Caisse Primaire                        │
│                                                         │
│  Bénéficiaire:   Fournisseur XYZ                        │
│  Catégorie:      Fournitures                            │
│  Motif:          Achat de craies et cahiers              │
│                                                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │  Montant payé:   75.000 FC                      │    │
│  │  (Soixante-quinze mille francs congolais)       │    │
│  └─────────────────────────────────────────────────┘    │
│                                                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Émis par:      Marie Lukusa (Caissier)                 │
│  Date:          20/08/2026 à 11h00                      │
│                                                         │
│          [CAISSE]              [SIGNATURE]               │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 2. Conversion montant en lettres

Fonction utilitaire pour convertir un montant en francs congolais en toutes lettres.

**Exemples :**
```
150.000  → "Cent cinquante mille francs congolais"
1.250.500 → "Un million deux cent cinquante mille cinq cents francs congolais"
75.000   → "Soixante-quinze mille francs congolais"
```

**Implémentation :** Module Python `receipts/utils.py`

---

## 3. Templates HTML/CSS

Chaque reçu est un template HTML stylé en CSS qui sera converti en PDF via WeasyPrint.

**Structure :**
```
receipts/
├── templates/
│   └── receipts/
│       ├── payment_receipt.html
│       ├── entry_receipt.html
│       └── expense_receipt.html
├── utils.py          # number_to_words, generate_receipt
└── views.py          # API endpoint pour générer le PDF
```

**CSS :**
- Police : Arial ou Times New Roman
- Largeur : A5 (148mm x 210mm) pour les reçus
- Marges : 15mm
- Bordures fines pour les sections
- Espace cachet : 40px x 40px
- Espace signature : ligne avec pointillés

---

## 4. Génération PDF

### 4.1 Endpoints

| Méthode | Endpoint                                    | Description                  |
|---------|---------------------------------------------|------------------------------|
| GET     | `/api/finance/payments/{id}/receipt/`    | Reçu de paiement PDF         |
| GET     | `/api/finance/entries/{id}/receipt/`     | Bon d'entrée PDF             |
| GET     | `/api/finance/expenses/{id}/receipt/`    | Bon de sortie PDF            |

### 4.2 Réponse

```
Content-Type: application/pdf
Content-Disposition: attachment; filename="REC-2026-0001.pdf"
```

### 4.3 Logique

```python
def generate_receipt_pdf(receipt_type, instance):
    """
    1. Charger le template HTML correspondant
    2. Injecter les données (context)
    3. Convertir montant en lettres
    4. Rendre le template avec WeasyPrint
    5. Retourner le PDF
    """
```

---

## 5. Impression depuis le navigateur

**UX :**
1. Après création d'un paiement → popup "Paiement enregistré. Imprimer le reçu ?"
2. Bouton "Imprimer" ouvre le PDF dans un nouvel onglet
3. L'utilisateur peut imprimer ou sauvegarder

**Alternative :** Lien direct vers le PDF dans l'historique des transactions.

---

## 6. Numérotation automatique

```python
def generate_receipt_number(prefix, model_class):
    """
    prefix: 'REC', 'ENT', 'DEP'
    Retourne le prochain numéro disponible
    Ex: REC-2026-0001, REC-2026-0002, ...
    """
    year = timezone.now().year
    last = model_class.objects.filter(
        receipt_number__startswith=f'{prefix}-{year}'
    ).order_by('-receipt_number').first()

    if last:
        last_num = int(last.receipt_number.split('-')[-1])
        new_num = last_num + 1
    else:
        new_num = 1

    return f'{prefix}-{year}-{new_num:04d}'
```

---

## 7. Cas limites

1. **Reçu déjà imprimé** → Toujours régénérable (PDF dynamique)
2. **Modification après impression** → Le reçu garde l'ancien numéro, un nouveau est créé si annulation
3. **Logo école manquant** → laisser vide
4. **Montant = 0** → Rejet (montant obligatoire)
