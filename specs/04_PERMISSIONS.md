# Specs — Rôles & Permissions

## 1. Matrice des rôles (Source : Documentation CGA Scholar)

| Fonctionnalité         | Promoteur      | Directeur      | Proviseur          | Caissier              |
|------------------------|----------------|----------------|--------------------|-----------------------|
| **PRÉSENCES**          |                |                |                    |                       |
| Voir sessions          | ✅ Lecture      | ✅ Lecture      | ✅ Création+Lecture | ❌ Aucun accès         |
| Créer session          | ❌              | ❌              | ✅                  | ❌                     |
| Encoder pointage       | ❌              | ❌              | ✅                  | ❌                     |
| Voir rapports          | ✅ Lecture      | ✅ Lecture      | ✅                  | ❌                     |
| **FINANCE**            |                |                |                    |                       |
| Paiements élèves       | ✅ Lecture      | ✅ Lecture      | ❌                  | ✅ Saisie + Reçus     |
| Entrées de fonds       | ✅ Lecture      | ✅ Lecture      | ❌                  | ✅ Saisie + Reçus     |
| Sorties de fonds       | ✅ Lecture      | ✅ Lecture      | ❌                  | ✅ Saisie + Reçus     |
| Rapports financiers    | ✅ Accès Complet| ✅ Accès Complet| ✅ Lecture          | ❌ (sauf propre caisse)|
| **ADMINISTRATION**     |                |                |                    |                       |
| Gérer écoles           | ✅              | ❌              | ❌                  | ❌                     |
| Gérer utilisateurs     | ✅              | ✅ (sauf.promo) | ❌                  | ❌                     |
| Gérer années scolaires | ✅              | ✅              | ❌                  | ❌                     |
| Encodage élèves        | ❌              | ❌              | ✅                  | ❌                     |
| Affectations           | ❌              | ❌              | ✅                  | ❌                     |

---

## 2. Hiérarchie des rôles

```
Promoteur (propriétaire/fondateur)
    └── Directeur (responsable opérationnel)
        └── Proviseur (responsable pédagogique)
            └── Caissier (gestion financière)
```

**Règles de permissions :**
- Un rôle ne peut JAMAIS accéder aux fonctions d'un rôle supérieur
- Le Caissier est limité à SA caisse uniquement
- Le Directeur peut voir mais PAS modifier les présences
- Le Proviseur peut gérer les présences ET les élèves (encodage/affectation)

---

## 3. Implémentation Django

### 3.1 Permissions personnalisées

```python
# users/permissions.py

class IsPromoteur(BasePermission):
    def has_permission(self, request, view):
        return request.user.role == 'promoteur'

class IsDirecteurOrAbove(BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ['promoteur', 'directeur']

class IsProviseurOrAbove(BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ['promoteur', 'directeur', 'proviseur']

class IsCaissier(BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ['caissier_primaire', 'caissier_secondaire']

class IsOwnCashRegister(BasePermission):
    """Le caissier ne peut accéder qu'à SA caisse"""
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'promoteur':
            return True
        if request.user.role == 'directeur':
            return True
        if request.user.role.startswith('caissier'):
            return obj.cash_register.cashier == request.user
        return False
```

### 3.2 Assignment des permissions aux vues

```python
# Exemple pour les vues de présence
class AttendanceSessionViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated, IsProviseurOrAbove]
    # ...

class AttendanceReportView(APIView):
    permission_classes = [IsAuthenticated, IsProviseurOrAbove]
    # ...

# Exemple pour les vues financières
class StudentPaymentViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated, IsCaissier]
    # ...

class FinancialReportView(APIView):
    permission_classes = [IsAuthenticated, IsDirecteurOrAbove]
    # ...
```

---

## 4. Logique de filtrage par rôle

### Caissier
```python
def get_queryset(self):
    if self.request.user.role.startswith('caissier'):
        # Ne montrer que les transactions de SA caisse
        return self.queryset.filter(
            cash_register__cashier=self.request.user
        )
    return self.queryset
```

### Proviseur
```python
# Peut voir les présences de SON école uniquement
def get_queryset(self):
    return self.queryset.filter(school=self.request.user.school)
```

---

## 5. Scénarios de test

| # | Scénario                               | Rôle        | Attendu   |
|---|----------------------------------------|-------------|-----------|
| 1 | Caissier tente d'accéder aux présences | Caissier    | 403       |
| 2 | Proviseur tente d'enregistrer paiement | Proviseur   | 403       |
| 3 | Directeur consulte rapports financiers | Directeur   | 200       |
| 4 | Caissier voit paiements autre caisse   | Caissier    | 403/Vide  |
| 5 | Enseignant voit ses présences          | Enseignant  | 200 (self)|
| 6 | Promoteur gère les écoles              | Promoteur   | 200       |
| 7 | Directeur tente de modifier présences  | Directeur   | 403       |
| 8 | Proviseur crée session de présence     | Proviseur   | 201       |
