# Biométrie — exploitation et déploiement

Module d'empreintes digitales pour l'enrôlement et le pointage du personnel.

## 1. Moteurs disponibles

L'ordre automatique est :

1. **NBIS** (`mindtct` + `bozorth3`) — recommandé en production.
2. Modules Python `mindtct`, `fingernet`, `afis` s'ils sont installés.
3. **Intégré (SIFT/OpenCV)** — fonctionne sans binaire externe.
4. **Hash de démonstration** — uniquement si `BIOMETRIC_DEMO_MODE=True`.

Le moteur intégré est utilisable en production pour un déploiement rapide,
mais reste moins précis qu'un moteur AFIS/NBIS. Le fallback par hash ne
compare pas des empreintes : il sert exclusivement aux données de démo.

## 2. Installation

```bash
pip install -r requirements.txt
```

`opencv-python-headless`, `numpy` et `cryptography` sont requis. Pour NBIS,
installez les binaires puis vérifiez :

```bash
mindtct -h
bozorth3 -h
```

L'état réel des moteurs est exposé à l'administrateur :

```bash
curl http://localhost:8000/api/attendance/fingerprints/diagnostics/ \
  -H "Authorization: Bearer $TOKEN"
```

## 3. Configuration

| Variable | Défaut | Rôle |
|---|---|---|
| `BIOMETRIC_BACKEND` | `auto` | `auto`, `nbis`, `mindtct`, `fingernet`, `afis` ou `builtin` |
| `BIOMETRIC_MATCH_THRESHOLD` | `0.30` | Seuil du moteur intégré (0–1) |
| `BIOMETRIC_NBIS_THRESHOLD` | `40` | Score brut minimal BOZORTH3 |
| `BIOMETRIC_MIN_QUALITY` | `35` | Qualité minimale à l'enrôlement |
| `BIOMETRIC_MAX_IMAGE_BYTES` | `5242880` | Taille maximale d'une image |
| `BIOMETRIC_DEMO_MODE` | `False` | Autorise le matching par hash (démo uniquement) |
| `BIOMETRIC_ENCRYPTION_KEY` | vide | Clé Fernet ou phrase secrète de chiffrement |

> En production : `BIOMETRIC_DEMO_MODE=False` et une clé de chiffrement
> stable. Sans clé, les gabarits sont stockés en clair.

## 4. Chiffrement au repos

Quand `BIOMETRIC_ENCRYPTION_KEY` est défini, chaque gabarit est chiffré avec
Fernet et préfixé `enc:v1:`. Le déchiffrement est automatique à la lecture.
Une clé perdue rend les gabarits existants inutilisables : sauvegardez-la
hors de la base de données. Les anciennes valeurs en clair restent lisibles.

## 5. API

Endpoints sous `/api/attendance/fingerprints/` :

| Méthode | Route | Accès | Description |
|---|---|---|---|
| `POST` | `extract/` | authentifié | Image → gabarit + qualité |
| `POST` | `enroll/` | admin école | Image + `staff` → nouveau gabarit |
| `POST` | `match/` | authentifié | Gabarit/image → enseignant identifié |
| `POST` | `clock-in/` | authentifié | Gabarit/image → présence du jour |
| `GET` | `diagnostics/` | admin école | Moteurs et seuils actifs |
| `GET/PATCH` | `{id}/` | authentifié / admin | Métadonnées (jamais `template_data`) |

### Enrôlement

```bash
curl -X POST http://localhost:8000/api/attendance/fingerprints/enroll/ \
  -H "Authorization: Bearer $TOKEN" \
  -F "staff=<staff_id>" \
  -F "image=@empreinte.png" \
  -F "is_primary=true"
```

### Pointage

```bash
curl -X POST http://localhost:8000/api/attendance/fingerprints/clock-in/ \
  -H "Authorization: Bearer $TOKEN" \
  -F "image=@empreinte.png"
```

Une sonde JSON (`template_data`) est aussi acceptée via `probe`. Une
correspondance ouvre ou réutilise la séance ouverte du jour pour la direction
de l'enseignant.

## 6. Sécurité et portée multi-écoles

- `template_data` est **write-only** : jamais renvoyé par l'API.
- Les listes, le matching et le pointage sont limités aux écoles de
  l'utilisateur (profil `Staff`, écoles possédées, ou super admin).
- L'enrôlement, la modification et les diagnostics sont réservés aux rôles
  `director`/`promoter` et au super administrateur.
- Limitation de débit : extraction 30/min, matching 60/min, pointage 60/min,
  enrôlement 10/h.
- Les images sont limitées en taille et validées (dimensions, format,
  qualité, nombre de minuties).
- Les enseignants désactivés ne sont plus candidats au matching.

## 7. Limites connues

- Pas de détection de vivacité (anti-spoof) : un capteur dédié ou un SDK
  biométrique certifié reste nécessaire pour un contrôle d'accès critique.
- Le moteur SIFT intégré n'est pas certifié AFIS. Calibrez
  `BIOMETRIC_MATCH_THRESHOLD` et `BIOMETRIC_MIN_QUALITY` sur des empreintes
  réelles avant la mise en production.
- Les scores NBIS et intégrés ne sont pas comparables entre eux.
- Le matching est volontairement limité à l'école de l'utilisateur ; le
  super administrateur peut interroger toutes les écoles.

## 8. Démo

Le jeu `seed_demo` crée des gabarits factices par hash. Pour les utiliser :

```bash
BIOMETRIC_DEMO_MODE=True python manage.py runserver
```

Sans ce mode, ces gabarits ne produisent aucune correspondance. Utilisez
`enroll/` avec une vraie image pour tester le moteur intégré ou NBIS.

## 9. Vérification

```bash
python manage.py check
python manage.py test attendance --parallel 1
python manage.py test --parallel 2
```
