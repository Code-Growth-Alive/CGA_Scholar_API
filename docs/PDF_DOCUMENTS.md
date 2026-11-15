# Documents PDF et impression

## Configuration du papier

La configuration est portée par `SchoolSettings` et est propre à chaque
établissement :

| Champ | Valeurs / usage |
|---|---|
| `paper_size` | `A4`, `A5`, `THERMAL_58`, `THERMAL_80`, `CUSTOM` |
| `paper_width_mm` | largeur utilisée pour `CUSTOM` |
| `paper_height_mm` | hauteur optionnelle utilisée pour `CUSTOM` |
| `show_logo_on_documents` | affiche le logo de l'école |
| `document_header` | texte complémentaire sous l'en-tête |
| `document_footer` | texte complémentaire en pied de page |

Les formats thermiques utilisent une hauteur automatique pour éviter de
couper un reçu long. Les formats A4/A5 utilisent une marge adaptée aux
rapports.

Exemple :

```bash
curl -X PATCH http://localhost:8000/api/settings/1/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "paper_size": "THERMAL_80",
    "paper_width_mm": "80.00",
    "show_logo_on_documents": true,
    "document_header": "Reçu officiel",
    "document_footer": "Merci pour votre paiement"
  }'
```

Le nom légal, le nom de l'école, l'adresse, le téléphone, l'e-mail et le logo
sont repris automatiquement depuis `School`.

## Endpoints disponibles

Tous les endpoints nécessitent une authentification et appliquent l'isolation
par établissement.

| Méthode | URL | Document |
|---|---|---|
| GET | `/api/transactions/{id}/receipt.pdf/` | Reçu d'un paiement élève |
| GET | `/api/transactions/{id}/voucher.pdf/` | Bon de recette ou bon de sortie |
| GET | `/api/cash-boxes/{id}/balance-sheet.pdf/` | État détaillé d'une caisse |
| GET | `/api/attendance/reports.pdf/` | Rapport de présence |
| GET | `/api/reports/solvency.pdf/` | État de solvabilité |
| GET | `/api/payslips/{id}/payslip.pdf/` | Fiche de paie |

Les rapports acceptent les mêmes paramètres de filtrage que leurs endpoints
JSON lorsqu'ils sont disponibles, notamment `from`, `to`, `group_by`,
`student` et `outstanding`.

## Déploiement

La génération est réalisée côté serveur avec WeasyPrint. La dépendance est
déclarée dans [requirements.txt](../requirements.txt). En environnement Linux,
les bibliothèques système requises par WeasyPrint doivent également être
installées selon la documentation de la distribution.

Les PDF sont générés à la demande et ne sont pas stockés sur le serveur. Les
réimpressions doivent donc être contrôlées par les droits et le journal
d'audit de l'opération originale.
