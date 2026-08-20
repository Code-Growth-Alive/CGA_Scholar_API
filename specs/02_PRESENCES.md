# Specs — Module 1 : Gestion des Présences Enseignants

## Objectif
Suivre précisément les prestations des enseignants pour garantir la transparence sur la présence effective dans l'établissement.

---

## 1. Modèles

### 1.1 AttendanceSession (Session de Présence)

| Champ        | Type         | Contraintes             | Description                    |
|--------------|--------------|-------------------------|--------------------------------|
| id           | BigAutoField | PK                      |                                |
| school       | ForeignKey   | -> School, PROTECT      | École                          |
| school_year  | ForeignKey   | -> SchoolYear, PROTECT  | Année scolaire                 |
| date         | DateField    |                         | Date de la session             |
| created_by   | ForeignKey   | -> User, PROTECT        | Proviseur qui crée la session  |
| is_closed    | BooleanField | default=False           | Session clôturée               |
| created_at   | DateTimeField| auto_now_add            |                                |

**Contraintes :**
- `unique_together = ['school', 'date']` → 1 session max par jour par école

**Règles métier :**
- Seul un Proviseur peut créer une session
- La date est auto-générée (jour courant) mais modifiable
- Une session peut être clôturée pour empêcher les modifications

---

### 1.2 TeacherAttendance (Pointage Enseignant)

| Champ        | Type         | Contraintes             | Description                    |
|--------------|--------------|-------------------------|--------------------------------|
| id           | BigAutoField | PK                      |                                |
| session      | ForeignKey   | -> AttendanceSession, CASCADE | Session de présence       |
| teacher      | ForeignKey   | -> Teacher, PROTECT     | Enseignant pointé              |
| status       | CharField    | choices, max_length=10  | present / absent / retard      |
| arrival_time | TimeField    | null, blank             | Heure d'arrivée (si retard)    |
| notes        | TextField    | blank                   | Observations                   |
| recorded_by  | ForeignKey   | -> User, PROTECT        | Qui a enregistré le pointage   |
| recorded_at  | DateTimeField| auto_now_add            |                                |

**CHOICES pour `status` :**
```python
ATTENDANCE_STATUS = [
    ('present', 'Présent'),
    ('absent', 'Absent'),
    ('retard', 'Retard'),
]
```

**Contraintes :**
- `unique_together = ['session', 'teacher']` → 1 pointage par enseignant par session

**Règles métier :**
- Seul le Proviseur peut encoder les présences
- Si status='retard', `arrival_time` est obligatoire
- Les enseignants non assignés à l'école n'apparaissent pas dans la liste

---

## 2. Fonctionnalités

### 2.1 Initialisation de session (Espace Proviseur)

**Trigger :** Bouton "Créer la session du jour"

**Comportement :**
1. Vérifier qu'aucune session n'existe déjà pour la date du jour
2. Créer une `AttendanceSession` avec la date du jour
3. Récupérer tous les enseignants actifs de l'école ayant des `TeacherAssignment` pour l'année scolaire active
4. Générer des lignes `TeacherAttendance` pré-remplies avec status='absent' (ou sans status pour coche manuelle)
5. Afficher la liste sous forme de tableau avec coches

**UX :**
```
┌─────────────────────────────────────────────────────────┐
│  SESSION DE PRÉSENCE — 20/08/2026                       │
│  École: Institut Lumière    Année: 2026-2027            │
├──────────────────┬──────────┬──────────┬────────┬───────┤
│ Enseignant       │ Matricule│ Status   │ Heure  │ Notes │
├──────────────────┼──────────┼──────────┼────────┼───────┤
│ ☑ Kabongo J.     │ ENS-223  │ Présent  │ 07:55  │       │
│ ☐ Mutombo P.     │ ENS-224  │ Absent   │   —    │       │
│ ☑ Tshisekedi M.  │ ENS-225  │ Retard   │ 08:15  │ ...   │
├──────────────────┴──────────┴──────────┴────────┴───────┤
│                                    [ Enregistrer ]      │
└─────────────────────────────────────────────────────────┘
```

### 2.2 Pointage rapide

**Fonctionnalités :**
- Clic sur l'état pour toggle: Absent → Présent → Retard → Absent
- Si "Retard" sélectionné → champ heure d'arrivée apparaît
- Bouton "Tous présents" pour cocher tout d'un coup
- Sauvegarde en lot (un seul POST pour tous les enseignants)

### 2.3 Rapports et statistiques

**Filtres disponibles :**
| Filtre       | Type       | Description                          |
|--------------|------------|--------------------------------------|
| date_start   | DateField  | Date de début de la période          |
| date_end     | DateField  | Date de fin de la période            |
| teacher      | FK         | Filtrer par enseignant               |
| status       | Choice     | Filtrer par statut                   |

**Statistiques affichées :**
- Nombre total de jours / présences / absences / retards
- Taux de présence (%) par enseignant
- Graphique d'évolution sur la période
- Top des absences / retards

**Vues :**
1. **Vue globale** : Tous les enseignants, stats agrégées
2. **Vue par enseignant** : Détail d'un enseignant sur la période
3. **Vue par jour** : Liste des présences d'un jour donné

### 2.4 Niveaux d'accès

| Rôle       | Voir sessions | Créer session | Encoder pointage | Voir rapports |
|------------|---------------|---------------|------------------|---------------|
| Promoteur  | ✅ Oui        | ❌ Non        | ❌ Non           | ✅ Oui        |
| Directeur  | ✅ Oui        | ❌ Non        | ❌ Non           | ✅ Oui        |
| Proviseur  | ✅ Oui        | ✅ Oui        | ✅ Oui           | ✅ Oui        |
| Caissier   | ❌ Non        | ❌ Non        | ❌ Non           | ❌ Non        |
| Enseignant | ❌ Non        | ❌ Non        | ❌ Non           | ❌ Non*       |

*Un enseignant ne voit que SA propre feuille de présence (self-service)

---

## 3. API Endpoints

| Méthode | Endpoint                          | Description                    | Rôle requis       |
|---------|-----------------------------------|--------------------------------|-------------------|
| POST    | `/api/presences/sessions/`        | Créer une session              | Proviseur         |
| GET     | `/api/presences/sessions/`        | Lister les sessions            | Proviseur+        |
| GET     | `/api/presences/sessions/{id}/`   | Détail d'une session           | Proviseur+        |
| PUT     | `/api/presences/sessions/{id}/close/` | Clôturer une session      | Proviseur         |
| POST    | `/api/presences/sessions/{id}/attendances/` | Enregistrer pointages | Proviseur     |
| GET     | `/api/presences/attendances/`     | Lister tous les pointages      | Proviseur+        |
| GET     | `/api/presences/reports/stats/`   | Statistiques de présence       | Proviseur+        |
| GET     | `/api/presences/reports/teacher/{id}/` | Rapport par enseignant  | Proviseur+        |

---

## 4. Flux de données

```
Proviseur crée session
    ↓
Système génère liste enseignants assignés
    ↓
Proviseur encode statut (coche)
    ↓
Sauvegarde en lot
    ↓
Données disponibles pour rapports
```

---

## 5. Cas limites

1. **Doublon de session** → Rejet avec message d'erreur
2. **Enseignant sans affectation** → N'apparaît pas dans la liste
3. **Modification après clôture** → Impossible
4. **Session sans pointage** → Autorisé (tous absents par défaut)
5. **Retard sans heure** → Validation rejetée
