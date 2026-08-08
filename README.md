# Quality Suite UPRAS

Suite intégrée de 5 modules pour la gestion de la qualité et sécurité des soins.
Inspirée des standards de gestion des risques de l'aviation civile.

## Les 5 modules

| Module | Analogie Aviation | Description |
|--------|-------------------|-------------|
| **Tableau de bord UPRAS** | Tour de contrôle | KPIs EI, gravité, taux de clôture, anomalies Z-score |
| **Near-Miss & Checklist** | ASRS | Signaux faibles, checklists OMS, culture signalement |
| **Staff Fatigue Monitor** | FRMS | Score fatigue par agent/pôle, alertes critique |
| **Risk Predictor** | FOQA | Score composite de risque, tendances, zones prioritaires |
| **RCA Assistant** | BEA | Analyse causes racines, méthode 5 Pourquoi, plan d'action |

## Lancer l'application

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Données

Sans upload : données simulées 2025 (180 EI, 95 near-miss, 12 agents, 52 semaines planning).

Format d'import attendu (CSV ou Excel) :
- **EI** : `id, date, pole, type_ei, gravite, statut, delai_cloture`
- **Actions** : `id_action, id_ei, pole, gravite, action, responsable, date_limite, statut_action, progression`

## Stack

Python · Pandas · Plotly · Streamlit · NumPy

## Playbook

Guide opératoire complet (Définitions/Process/Documentation/Templates) : [`PLAYBOOK.md`](PLAYBOOK.md).

## Construite par

**Gisèle Metouck** — AI Product Manager & Data Analyst  
Expérience terrain : CHU de Rouen (200+ flux HAS/semaine, 2025)  
[LinkedIn](https://linkedin.com/in/giselemetouck)
# -quality_suite_upras
