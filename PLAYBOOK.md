# Playbook — Quality Suite UPRAS

> Guide opératoire structuré en 4 volets (Définitions / Process / Documentation / Templates).
> Suite inspirée des standards de gestion des risques de l'aviation civile, appliqués à la
> qualité et sécurité des soins. Voir [`README.md`](README.md) pour le contexte complet.
> **Dernière mise à jour** : 08/08/2026

---

## 1. Définitions

| Terme | Définition |
|---|---|
| **EI / EIG** | Événement Indésirable / Événement Indésirable Grave — signalement de sécurité des soins |
| **Near-miss** | Incident évité de justesse, signalé volontairement (culture de signalement, pas de sanction) |
| **Z-score** | Mesure statistique d'écart à la moyenne — utilisée ici pour détecter des volumes ou taux anormaux |
| **FRMS / FOQA / BEA** | Analogies aviation reprises pour chaque module (voir tableau ci-dessous) |

**Les 5 modules et leur analogie aviation** (détail dans `README.md`) :
1. Tableau de bord UPRAS (Tour de contrôle) — KPIs EI, gravité, taux de clôture
2. Near-Miss & Checklist (ASRS) — signaux faibles, checklists OMS
3. Staff Fatigue Monitor (FRMS) — score fatigue par agent/pôle
4. Risk Predictor (FOQA) — score composite de risque
5. RCA Assistant (BEA) — analyse causes racines, méthode 5 Pourquoi

## 2. Process

```mermaid
flowchart LR
    A[Signalement EI/Near-miss] --> B[Codification & scoring]
    B --> C[Détection anomalies Z-score]
    C --> D[RCA & plan d'action]
    D --> E[Suivi de clôture]
```

1. **Signalement** — EI et near-miss saisis (ou uploadés), gravité codifiée.
2. **Scoring & détection** — Z-score automatique sur volumes mensuels/par pôle pour repérer les dérives statistiques, pas seulement les gros événements isolés.
3. **RCA** — méthode 5 Pourquoi guidée pour les événements qui le nécessitent.
4. **Suivi** — statut/responsable/échéance jusqu'à clôture, avec retards visibles.

**Point de décision réutilisable** : détecter les anomalies par Z-score plutôt que par seuil fixe évite de rater une dérive progressive (ex: hausse lente sur 3 mois) qu'un seuil statique ne capterait qu'une fois franchi.

## 3. Documentation

- [`README.md`](README.md) — les 5 modules, format de données, stack

## 4. Templates réutilisables

- **Détection Z-score sans scipy** (`app.py`) — pattern de calcul manuel réutilisable dans tout contexte de suivi de volumes (pas seulement santé).
- **Format de données EI/Actions** (`README.md` §"Données acceptées") — structure directement transposable à un autre référentiel de gestion des risques.

**Règle de transposition** : les 5 analogies aviation → santé (§1) sont le vrai atout différenciant à mettre en avant en prospection — c'est ce qui distingue ce projet d'un simple dashboard qualité générique.

---

*Gisèle Metouck — Consultante Data Steward & Gouvernance · [GitHub](https://github.com/Kingdmfncr)*
