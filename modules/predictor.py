import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from data.demo_data import POLES, TYPES_EI, CATEGORIES_CAUSES

C_PRIMARY  = "#00C896"
C_SECONDARY= "#F5C842"
C_DANGER   = "#E85D5D"
C_WARNING  = "#F5A623"
C_BG       = "#0A0A0F"
C_SURF     = "#14141C"
C_SURF2    = "#1E1E2E"
C_TEXT     = "#F0F0F5"
C_MUTED    = "#6B7280"
C_BORDER   = "#2A2A3E"

COLORS = {
    "primary": C_PRIMARY, "secondary": C_SECONDARY, "danger": C_DANGER,
    "warning": C_WARNING, "bg": C_BG, "surface": C_SURF,
    "surface2": C_SURF2, "text": C_TEXT, "muted": C_MUTED, "border": C_BORDER,
}

CHART_DEFAULTS = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color=C_TEXT, family="Inter, sans-serif"),
    margin=dict(l=20, r=20, t=40, b=20),
)

RISK_LABELS = ["Faible", "Modere", "Eleve", "Critique"]
RISK_COLORS = [C_PRIMARY, C_SECONDARY, C_WARNING, C_DANGER]


def _compute_risk_scores(ei_df, fat_df, nm_df, poles):
    rows = []
    for pole in poles:
        ei_p  = ei_df[ei_df["pole"] == pole]
        nm_p  = nm_df[nm_df["pole"] == pole] if nm_df is not None and len(nm_df) > 0 else pd.DataFrame()
        fat_p = fat_df[fat_df["pole"] == pole] if fat_df is not None and len(fat_df) > 0 else pd.DataFrame()

        n_ei  = len(ei_p)
        ei_score   = min(40, int(n_ei / 3))
        n_eig      = len(ei_p[ei_p["gravite"] == "EIG"])
        grav_score = min(30, n_eig * 5)

        fat_score = 0
        if len(fat_p) > 0:
            pct_critique = len(fat_p[fat_p["critique"]]) / max(len(fat_p), 1)
            fat_score = min(20, int(pct_critique * 100))

        nm_score = 0
        if len(nm_p) > 0:
            ratio = len(nm_p) / max(n_ei, 1)
            nm_score = max(0, 10 - int(ratio * 2))
        else:
            nm_score = 10

        total = ei_score + grav_score + fat_score + nm_score
        level = 0 if total < 20 else 1 if total < 40 else 2 if total < 60 else 3

        rows.append({
            "pole": pole, "score_total": total, "score_ei": ei_score,
            "score_gravite": grav_score, "score_fatigue": fat_score,
            "score_nm": nm_score, "niveau": RISK_LABELS[level],
            "couleur": RISK_COLORS[level], "n_ei": n_ei, "n_eig": n_eig,
        })
    return pd.DataFrame(rows).sort_values("score_total", ascending=False)


def render(ei_df, fat_df, nm_df, pole_filtre, mois_range):
    st.markdown(f"<h2 style='color:{C_TEXT};'>Risk Predictor</h2>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='color:{C_MUTED};'>Prediction du risque operationnel - analogie FOQA aviation</p>",
        unsafe_allow_html=True
    )

    ei_f = ei_df[
        ei_df["pole"].isin(pole_filtre) &
        (ei_df["mois"] >= mois_range[0]) &
        (ei_df["mois"] <= mois_range[1])
    ]
    fat_f = fat_df[fat_df["pole"].isin(pole_filtre)] if fat_df is not None else pd.DataFrame()
    nm_f  = nm_df[
        nm_df["pole"].isin(pole_filtre) &
        (nm_df["mois"] >= mois_range[0]) &
        (nm_df["mois"] <= mois_range[1])
    ] if nm_df is not None else pd.DataFrame()

    risk_df = _compute_risk_scores(ei_f, fat_f, nm_f, list(pole_filtre))

    tabs = st.tabs(["Scores de risque", "Tendances", "Facteurs de risque", "Plan de reduction"])

    with tabs[0]:
        n_critique = len(risk_df[risk_df["niveau"] == "Critique"])
        n_eleve    = len(risk_df[risk_df["niveau"] == "Eleve"])
        score_max  = int(risk_df["score_total"].max()) if len(risk_df) > 0 else 0
        pole_max   = risk_df.iloc[0]["pole"] if len(risk_df) > 0 else "-"

        c1, c2, c3, c4 = st.columns(4)
        def kpi(col, label, val, color=None):
            c = color or C_PRIMARY
            col.markdown(
                f"<div style='background:{C_SURF};border:1px solid {C_BORDER};"
                f"border-radius:12px;padding:20px;text-align:center;'>"
                f"<div style='color:{C_MUTED};font-size:0.75rem;text-transform:uppercase;'>{label}</div>"
                f"<div style='color:{c};font-size:2rem;font-weight:700;margin:8px 0;'>{val}</div>"
                f"</div>", unsafe_allow_html=True
            )
        kpi(c1, "Poles critiques", n_critique, C_DANGER)
        kpi(c2, "Poles a risque eleve", n_eleve, C_WARNING)
        kpi(c3, "Score max", score_max)
        top_color = C_DANGER if n_critique > 0 else C_WARNING
        kpi(c4, "Pole prioritaire", pole_max, top_color)

        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            fig = go.Figure(go.Bar(
                y=risk_df["pole"], x=risk_df["score_total"],
                orientation="h",
                marker_color=risk_df["couleur"].tolist(),
                text=[f"{row['score_total']}/100 - {row['niveau']}" for _, row in risk_df.iterrows()],
                textposition="outside"
            ))
            fig.update_layout(title="Score de risque composite par pole", **CHART_DEFAULTS)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            niveau_counts = risk_df["niveau"].value_counts().reindex(RISK_LABELS).fillna(0)
            fig2 = go.Figure(go.Pie(
                labels=RISK_LABELS, values=niveau_counts.values,
                hole=0.55, marker_colors=RISK_COLORS
            ))
            fig2.update_layout(title="Repartition des niveaux de risque", **CHART_DEFAULTS)
            st.plotly_chart(fig2, use_container_width=True)

        st.dataframe(
            risk_df[["pole", "niveau", "score_total", "score_ei", "score_gravite", "score_fatigue", "score_nm", "n_eig"]].rename(columns={
                "pole": "Pole", "niveau": "Niveau", "score_total": "Score /100",
                "score_ei": "EI (40)", "score_gravite": "Gravite (30)",
                "score_fatigue": "Fatigue (20)", "score_nm": "NM inv (10)", "n_eig": "EIG"
            }),
            use_container_width=True, hide_index=True
        )

    with tabs[1]:
        st.markdown(f"<h3 style='color:{C_TEXT};'>Evolution du risque dans le temps</h3>", unsafe_allow_html=True)

        ei_graves = ei_f[ei_f["gravite"].isin(["Grave", "EIG"])].groupby("mois").size().reset_index(name="n")
        ei_total  = ei_f.groupby("mois").size().reset_index(name="total")
        evol = ei_graves.merge(ei_total, on="mois").sort_values("mois")
        evol["taux_grave"] = (evol["n"] / evol["total"] * 100).round(1)

        fig3 = go.Figure()
        fig3.add_trace(go.Bar(name="EI Grave + EIG", x=evol["mois"], y=evol["n"],
                              marker_color=C_DANGER, opacity=0.8))
        fig3.add_trace(go.Scatter(name="% sur total EI", x=evol["mois"], y=evol["taux_grave"],
                                  mode="lines+markers", yaxis="y2",
                                  line=dict(color=C_SECONDARY, width=2)))
        fig3.update_layout(
            title="EI graves et EIG par mois",
            yaxis2=dict(title="% sur total", overlaying="y", side="right",
                        color=C_MUTED, showgrid=False),
            **CHART_DEFAULTS
        )
        st.plotly_chart(fig3, use_container_width=True)

        monthly = ei_f.groupby("mois").size().reset_index(name="n")
        if len(monthly) >= 3:
            m = monthly["n"].mean()
            s = monthly["n"].std()
            monthly["z"] = ((monthly["n"] - m) / s).round(2) if s > 0 else 0
            monthly["anomalie"] = monthly["z"].abs() > 1.5

            col1, col2 = st.columns(2)
            with col1:
                colors_bar = [C_DANGER if a else C_PRIMARY for a in monthly["anomalie"]]
                fig4 = go.Figure(go.Bar(x=monthly["mois"], y=monthly["n"], marker_color=colors_bar))
                fig4.update_layout(title="Volume EI mensuel (rouge = anomalie Z>1.5)", **CHART_DEFAULTS)
                st.plotly_chart(fig4, use_container_width=True)
            with col2:
                fig5 = go.Figure(go.Scatter(
                    x=monthly["mois"], y=monthly["z"], mode="lines+markers",
                    line=dict(color=C_SECONDARY),
                    fill="tozeroy", fillcolor="rgba(245,200,66,0.08)"
                ))
                fig5.add_hline(y=1.5, line_dash="dot", line_color=C_DANGER)
                fig5.add_hline(y=-1.5, line_dash="dot", line_color=C_DANGER)
                fig5.update_layout(title="Z-score mensuel", **CHART_DEFAULTS)
                st.plotly_chart(fig5, use_container_width=True)

    with tabs[2]:
        st.markdown(f"<h3 style='color:{C_TEXT};'>Analyse des facteurs de risque</h3>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            type_counts = ei_f["type_ei"].value_counts().reset_index()
            type_counts.columns = ["type", "n"]
            fig6 = go.Figure(go.Bar(x=type_counts["n"], y=type_counts["type"],
                                    orientation="h", marker_color=C_PRIMARY))
            fig6.update_layout(title="Types d'EI les plus frequents", **CHART_DEFAULTS)
            st.plotly_chart(fig6, use_container_width=True)

        with col2:
            from data.demo_data import GRAVITES
            heat = ei_f.groupby(["type_ei", "gravite"]).size().unstack(fill_value=0)
            for g in GRAVITES:
                if g not in heat.columns:
                    heat[g] = 0
            heat = heat[GRAVITES]
            fig7 = go.Figure(go.Heatmap(
                z=heat.values, x=heat.columns.tolist(), y=heat.index.tolist(),
                colorscale=[[0, "#14141C"], [0.5, C_SECONDARY], [1, C_DANGER]],
                text=heat.values, texttemplate="%{text}", showscale=True
            ))
            fig7.update_layout(title="Type EI x Gravite", **CHART_DEFAULTS)
            st.plotly_chart(fig7, use_container_width=True)

        recurrence = ei_f.groupby(["type_ei", "pole"]).size().reset_index(name="n")
        recurrence_haute = recurrence[recurrence["n"] >= 5].sort_values("n", ascending=False)
        if len(recurrence_haute) > 0:
            st.markdown(f"<h4 style='color:{C_WARNING};'>Risques systemiques (meme type, meme pole, 5+ occurrences)</h4>",
                        unsafe_allow_html=True)
            st.dataframe(recurrence_haute.rename(columns={"type_ei": "Type EI", "pole": "Pole", "n": "Occurrences"}),
                         use_container_width=True, hide_index=True)

    with tabs[3]:
        st.markdown(f"<h3 style='color:{C_TEXT};'>Plan de reduction des risques</h3>", unsafe_allow_html=True)

        top3 = risk_df.head(3)
        for _, row in top3.iterrows():
            color = row["couleur"]
            pole_name = row["pole"]
            niveau = row["niveau"]
            score = row["score_total"]

            actions = []
            if row["score_ei"] > 20:
                actions.append("Audit processus - volume EI anormal")
            if row["score_gravite"] > 15:
                actions.append("RCA obligatoire sur tous les EIG du pole")
            if row["score_fatigue"] > 10:
                actions.append("Revision planning - agents en fatigue critique")
            if row["score_nm"] > 7:
                actions.append("Campagne signalement near-miss - culture a renforcer")

            actions_html = "".join([f"<li>{a}</li>" for a in actions]) if actions else "<li>Surveillance standard</li>"
            st.markdown(
                f"<div style='background:{C_SURF};border:1px solid {color};"
                f"border-radius:12px;padding:20px;margin-bottom:12px;'>"
                f"<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;'>"
                f"<strong style='color:{color};font-size:1.1rem;'>{pole_name}</strong>"
                f"<span style='background:{color}22;color:{color};padding:4px 12px;border-radius:20px;font-size:0.8rem;'>"
                f"{niveau} - {score}/100</span></div>"
                f"<ul style='color:{C_TEXT};margin:0;padding-left:20px;'>{actions_html}</ul>"
                f"</div>",
                unsafe_allow_html=True
            )
