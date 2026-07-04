import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

POLES = ["Cardiologie", "Urgences", "Chirurgie", "Médecine Interne",
         "Gériatrie", "Maternité", "Réanimation"]

TYPES_EI = ["Chute", "Erreur médicamenteuse", "Infection nosocomiale",
            "Escarre", "Erreur d'identification", "Incident matériel", "Autre"]

GRAVITES = ["Mineur", "Modéré", "Grave", "EIG"]
STATUTS_EI = ["Ouvert", "En cours d'analyse", "Action en cours", "Clôturé"]
STATUTS_ACTION = ["À faire", "En cours", "En retard", "Terminé"]

TYPES_NEARMISS = ["Erreur médicamenteuse évitée", "Chute évitée de justesse",
                  "Confusion patient", "Oubli de matériel", "Défaut communication",
                  "Équipement défaillant", "Procédure non respectée"]

CATEGORIES_CAUSES = ["Facteur humain", "Matériel / Équipement",
                     "Organisation / Process", "Environnement", "Communication", "Formation"]

AGENTS = ["Dr. Martin", "Mme. Dupont", "M. Bernard", "Dr. Rousseau",
          "Mme. Leroy", "M. Petit", "Dr. Moreau", "Mme. Simon",
          "M. Laurent", "Dr. Blanc", "Mme. Garcia", "M. Thomas"]


def generate_ei(n=180, seed=42):
    random.seed(seed)
    np.random.seed(seed)
    start = datetime(2025, 1, 1)
    dates = [start + timedelta(days=random.randint(0, 364)) for _ in range(n)]
    df = pd.DataFrame({
        "id":          [f"EI-2025-{str(i+1).zfill(3)}" for i in range(n)],
        "date":        sorted(dates),
        "pole":        [random.choice(POLES) for _ in range(n)],
        "type_ei":     [random.choice(TYPES_EI) for _ in range(n)],
        "gravite":     random.choices(GRAVITES, weights=[0.45, 0.30, 0.18, 0.07], k=n),
        "statut":      random.choices(STATUTS_EI, weights=[0.10, 0.15, 0.25, 0.50], k=n),
        "delai_cloture": [random.randint(1, 90) if random.random() > 0.3 else None for _ in range(n)],
    })
    df["mois"] = pd.to_datetime(df["date"]).dt.to_period("M").astype(str)
    return df


def generate_actions(ei_df, seed=42):
    random.seed(seed)
    ei_sel = ei_df[ei_df["gravite"].isin(["Grave", "EIG", "Modéré"])].copy()
    rows = []
    for _, row in ei_sel.iterrows():
        rows.append({
            "id_action":    f"AC-{row['id']}",
            "id_ei":        row["id"],
            "pole":         row["pole"],
            "gravite":      row["gravite"],
            "action":       f"Plan correctif — {row['type_ei']}",
            "responsable":  random.choice(AGENTS),
            "date_limite":  (row["date"] + timedelta(days=random.randint(14, 60))).strftime("%Y-%m-%d"),
            "statut_action": random.choices(STATUTS_ACTION, weights=[0.15, 0.30, 0.15, 0.40], k=1)[0],
            "progression":  random.randint(0, 100),
        })
    return pd.DataFrame(rows)


def generate_nearmiss(n=95, seed=42):
    random.seed(seed)
    start = datetime(2025, 1, 1)
    dates = [start + timedelta(days=random.randint(0, 364)) for _ in range(n)]
    df = pd.DataFrame({
        "id":           [f"NM-2025-{str(i+1).zfill(3)}" for i in range(n)],
        "date":         sorted(dates),
        "pole":         [random.choice(POLES) for _ in range(n)],
        "type":         [random.choice(TYPES_NEARMISS) for _ in range(n)],
        "cause_racine": [random.choice(CATEGORIES_CAUSES) for _ in range(n)],
        "gravite_potentielle": random.choices(["Faible", "Modérée", "Élevée"], weights=[0.40, 0.40, 0.20], k=n),
        "anonyme":      [random.choice([True, False]) for _ in range(n)],
        "description":  ["Signalement near-miss UPRAS" for _ in range(n)],
    })
    df["mois"] = pd.to_datetime(df["date"]).dt.to_period("M").astype(str)
    return df


def generate_checklists(n=60, seed=42):
    random.seed(seed)
    start = datetime(2025, 1, 1)
    items_oms = [
        "Identité patient confirmée",
        "Site opératoire marqué",
        "Allergie vérifiée",
        "Consentement signé",
        "Matériel stérile vérifié",
        "Équipe présentée",
        "Antibioprophylaxie administrée",
        "Imagerie disponible",
    ]
    rows = []
    for i in range(n):
        date = start + timedelta(days=random.randint(0, 364))
        pole = random.choice(["Chirurgie", "Maternité", "Réanimation", "Cardiologie"])
        completion = random.randint(5, 8)
        rows.append({
            "id":         f"CL-2025-{str(i+1).zfill(3)}",
            "date":       date,
            "pole":       pole,
            "operateur":  random.choice(AGENTS),
            "items_total": 8,
            "items_valides": completion,
            "taux_completion": round(completion / 8 * 100, 1),
            "conforme":   completion == 8,
        })
    return pd.DataFrame(rows)


def generate_planning(seed=42):
    random.seed(seed)
    start = datetime(2025, 1, 1)
    rows = []
    for agent in AGENTS:
        pole = random.choice(POLES)
        for week in range(52):
            for day in range(7):
                if random.random() > 0.35:
                    date = start + timedelta(weeks=week, days=day)
                    heures = random.choices([8, 10, 12, 14], weights=[0.3, 0.35, 0.25, 0.10])[0]
                    nuit = random.random() > 0.75
                    rows.append({
                        "agent":   agent,
                        "pole":    pole,
                        "date":    date,
                        "heures":  heures,
                        "nuit":    nuit,
                        "semaine": date.strftime("%Y-S%V"),
                    })
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    return df


def compute_fatigue_scores(planning_df):
    rows = []
    for agent in planning_df["agent"].unique():
        df_a = planning_df[planning_df["agent"] == agent].sort_values("date")
        pole = df_a["pole"].iloc[0]
        for _, row in df_a.iterrows():
            date = row["date"]
            window = df_a[(df_a["date"] >= date - timedelta(days=6)) & (df_a["date"] <= date)]
            heures_7j = window["heures"].sum()
            nuits_7j  = window["nuit"].sum()
            score = min(100, int(heures_7j / 84 * 60 + nuits_7j * 8))
            rows.append({
                "agent":      agent,
                "pole":       pole,
                "date":       date,
                "semaine":    row["semaine"],
                "heures_7j":  heures_7j,
                "nuits_7j":   nuits_7j,
                "score_fatigue": score,
                "alerte":     score >= 60,
                "critique":   score >= 80,
            })
    return pd.DataFrame(rows)


def generate_rca(ei_df, seed=42):
    random.seed(seed)
    eig = ei_df[ei_df["gravite"] == "EIG"].copy()
    rows = []
    for _, row in eig.iterrows():
        causes = random.sample(CATEGORIES_CAUSES, k=random.randint(2, 4))
        rows.append({
            "id_rca":    f"RCA-{row['id']}",
            "id_ei":     row["id"],
            "pole":      row["pole"],
            "type_ei":   row["type_ei"],
            "date_ei":   row["date"],
            "statut_rca": random.choice(["En cours", "Finalisé", "Validé"]),
            "causes_identifiees": ", ".join(causes),
            "why1":      f"L'incident s'est produit lors d'une {row['type_ei'].lower()}",
            "why2":      "Le protocole n'a pas été respecté",
            "why3":      "La formation sur ce protocole date de plus de 2 ans",
            "why4":      "Aucune session de rappel n'était planifiée",
            "why5":      "Absence de système de suivi des formations obligatoires",
            "cause_racine": random.choice(CATEGORIES_CAUSES),
            "action_principale": f"Mise à jour protocole {row['type_ei'].lower()} + formation obligatoire",
            "responsable": random.choice(AGENTS),
            "date_limite": (row["date"] + timedelta(days=45)).strftime("%Y-%m-%d"),
        })
    return pd.DataFrame(rows)
