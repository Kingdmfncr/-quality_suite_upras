import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from io import BytesIO
from data.demo_data import POLES, TYPES_EI, GRAVITES, STATUTS_EI, STATUTS_ACTION, AGENTS

COLORS = {
    "primary": "#00C896", "secondary": "#F5C842", "danger": "#E85D5D",
    "warning": "#F5A623", "bg": "#0A0A0F", "surface": "#14141C",
    "surface2": "#1E1E2E", "text": "#F0F0F5", "muted": "#6B7280", "border": "#2A2A3E",
}

CHART_DEFAULTS = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color=COLORS["text"], family="Inter, sans-serif"),
    margin=dict(l=20, r=20, t=40, b=20),
)

GRAVITE_COLORS = {
    "Mineur": COLORS["primary"],
    "Modéré": COLORS["secondary"],
    "Grave":  COLORS["warning"],
    "EIG":    COLORS["danger"],
}


def render(ei_df, actions_df, pole_filtre, mois_range):
    st.markdown(f"<h2 style='color:{COLORS['text']};'>Tableau de bord UPRAS</h2>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='color:{COLORS['muted']};'>Unité de Prévention des Risques Associés aux Soins — "
        f"Suivi EI, actions correctives et détection d'anomalies</p>", unsafe_allow_html=True
    )

    ei = ei_df[
        ei_df["pole"].isin(pole_filtre) &
        (ei_df["mois"] >= mois_range[0]) &
        (ei_df["mois"] <= mois_range[1])
    ]
    ac = actions_df[actions_df["pole"].isin(pole_filtre)]

    tabs = st.tabs(["📊 Vue globale", "📂 Catégories", "🏥 Par pôle", "🚨 Anomalies", "✅ Actions", "📤 Export"])

    # ── TAB 1 ─────────────────────────────────────────────────────────────────
    with tabs[0]:
        n_ei    = len(ei)
        n_eig   = len(ei[ei["gravite"] == "EIG"])
        cloture = ei[ei["statut"] == "Clôturé"]
        taux    = round(len(cloture) / max(n_ei, 1) * 100, 1)
        delai   = round(ei["delai_cloture"].dropna().mean(), 1)

        c1, c2, c3, c4 = st.columns(4)
        def kpi(col, label, val, unit="", color=None):
            c = color or COLORS["primary"]
            bg = COLORS["surface"]
            bd = COLORS["border"]
            mu = COLORS["muted"]
            col.markdown(
                f"<div style='background:{bg};border:1px solid {bd};"
                f"border-radius:12px;padding:20px;text-align:center;'>"
                f"<div style='color:{mu};font-size:0.75rem;text-transform:uppercase;letter-spacing:1px;'>{label}</div>"
                f"<div style='color:{c};font-size:2rem;font-weight:700;margin:8px 0;'>{val}"
                f"<span style='font-size:1rem;'>{unit}</span></div>"
                f"</div>", unsafe_allow_html=True
            )
        kpi(c1, "Total EI signalés", n_ei)
        kpi(c2, "EIG", n_eig, color=COLORS["danger"])
        kpi(c3, "Taux de clôture", taux, "%")
        kpi(c4, "Délai moyen clôture", delai, "j")

        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            monthly = ei.groupby("mois").size().reset_index(name="n").sort_values("mois")
            fig = go.Figure(go.Bar(x=monthly["mois"], y=monthly["n"],
                                   marker_color=COLORS["primary"]))
            fig.update_layout(title="EI signalés par mois", **CHART_DEFAULTS)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            grav_counts = ei["gravite"].value_counts().reindex(GRAVITES).fillna(0)
            fig2 = go.Figure(go.Pie(
                labels=GRAVITES, values=grav_counts.values, hole=0.55,
                marker_colors=[GRAVITE_COLORS[g] for g in GRAVITES]
            ))
            fig2.update_layout(title="Répartition par gravité", **CHART_DEFAULTS)
            st.plotly_chart(fig2, use_container_width=True)

    # ── TAB 2 ─────────────────────────────────────────────────────────────────
    with tabs[1]:
        col1, col2 = st.columns(2)
        with col1:
            type_counts = ei["type_ei"].value_counts().reset_index()
            type_counts.columns = ["type", "n"]
            fig3 = go.Figure(go.Bar(
                x=type_counts["n"], y=type_counts["type"],
                orientation="h", marker_color=COLORS["secondary"]
            ))
            fig3.update_layout(title="Types d'EI", **CHART_DEFAULTS)
            st.plotly_chart(fig3, use_container_width=True)

        with col2:
            heat = ei.groupby(["type_ei", "gravite"]).size().unstack(fill_value=0)
            for g in GRAVITES:
                if g not in heat.columns:
                    heat[g] = 0
            heat = heat[GRAVITES]
            fig4 = go.Figure(go.Heatmap(
                z=heat.values, x=heat.columns.tolist(), y=heat.index.tolist(),
                colorscale=[[0, "#14141C"], [0.5, COLORS["secondary"]], [1, COLORS["danger"]]],
                text=heat.values, texttemplate="%{text}", showscale=True
            ))
            fig4.update_layout(title="Type × Gravité", **CHART_DEFAULTS)
            st.plotly_chart(fig4, use_container_width=True)

    # ── TAB 3 ─────────────────────────────────────────────────────────────────
    with tabs[2]:
        pole_stats = ei.groupby("pole").agg(
            n_ei=("id", "count"),
            n_eig=("gravite", lambda x: (x == "EIG").sum()),
            taux_cloture=("statut", lambda x: round((x == "Clôturé").sum() / max(len(x), 1) * 100, 1))
        ).reset_index()

        fig5 = go.Figure(go.Bar(
            y=pole_stats["pole"], x=pole_stats["n_ei"],
            orientation="h", marker_color=COLORS["primary"],
            name="EI", text=pole_stats["n_ei"], textposition="outside"
        ))
        fig5.update_layout(title="Nombre d'EI par pôle", **CHART_DEFAULTS)
        st.plotly_chart(fig5, use_container_width=True)

        col1, col2 = st.columns(2)
        with col1:
            fig6 = go.Figure(go.Bar(
                y=pole_stats["pole"], x=pole_stats["taux_cloture"],
                orientation="h",
                marker_color=[COLORS["primary"] if t >= 70 else COLORS["warning"] if t >= 50 else COLORS["danger"]
                              for t in pole_stats["taux_cloture"]],
                text=[str(t) + "%" for t in pole_stats["taux_cloture"]],
                textposition="outside"
            ))
            fig6.update_layout(title="Taux de clôture par pôle", **CHART_DEFAULTS)
            st.plotly_chart(fig6, use_container_width=True)
        with col2:
            fig7 = go.Figure(go.Bar(
                y=pole_stats["pole"], x=pole_stats["n_eig"],
                orientation="h", marker_color=COLORS["danger"],
                text=pole_stats["n_eig"], textposition="outside"
            ))
            fig7.update_layout(title="EIG par pôle", **CHART_DEFAULTS)
            st.plotly_chart(fig7, use_container_width=True)

    # ── TAB 4 ─────────────────────────────────────────────────────────────────
    with tabs[3]:
        monthly = ei.groupby("mois").size().reset_index(name="n").sort_values("mois")
        if len(monthly) >= 3:
            m = monthly["n"].mean()
            s = monthly["n"].std()
            monthly["z"] = ((monthly["n"] - m) / s).round(2) if s > 0 else 0.0
            monthly["anomalie"] = monthly["z"].abs() > 1.5

            n_anomalies = monthly["anomalie"].sum()
            col1, col2 = st.columns(2)
            col1.metric("Mois avec anomalie détectée", int(n_anomalies))
            col2.metric("Seuil Z-score", "±1.5")

            colors_bar = [COLORS["danger"] if a else COLORS["primary"] for a in monthly["anomalie"]]
            fig8 = go.Figure(go.Bar(x=monthly["mois"], y=monthly["n"], marker_color=colors_bar))
            fig8.update_layout(title="Volume mensuel — anomalies en rouge", **CHART_DEFAULTS)
            st.plotly_chart(fig8, use_container_width=True)

            anomalies_data = monthly[monthly["anomalie"]][["mois", "n", "z"]]
            if len(anomalies_data) > 0:
                st.dataframe(anomalies_data.rename(columns={"mois": "Mois", "n": "Volume", "z": "Z-score"}),
                             use_container_width=True, hide_index=True)
        else:
            st.info("Données insuffisantes pour la détection d'anomalies (min 3 mois).")

    # ── TAB 5 ─────────────────────────────────────────────────────────────────
    with tabs[4]:
        n_retard = len(ac[ac["statut_action"] == "En retard"])
        n_done   = len(ac[ac["statut_action"] == "Terminé"])
        pct_done = round(n_done / max(len(ac), 1) * 100, 1)

        c1, c2, c3 = st.columns(3)
        c1.metric("Actions totales", len(ac))
        c2.metric("En retard", n_retard)
        c3.metric("Terminées", str(pct_done) + "%")

        statut_counts = ac["statut_action"].value_counts().reset_index()
        statut_counts.columns = ["statut", "n"]
        color_map = {"À faire": COLORS["muted"], "En cours": COLORS["secondary"],
                     "En retard": COLORS["danger"], "Terminé": COLORS["primary"]}
        fig9 = go.Figure(go.Bar(
            x=statut_counts["statut"], y=statut_counts["n"],
            marker_color=[color_map.get(s, COLORS["primary"]) for s in statut_counts["statut"]]
        ))
        fig9.update_layout(title="Statut des actions correctives", **CHART_DEFAULTS)
        st.plotly_chart(fig9, use_container_width=True)

        retards = ac[ac["statut_action"] == "En retard"].sort_values("date_limite")
        if len(retards) > 0:
            st.markdown(f"<h4 style='color:{COLORS['danger']};'>Actions en retard</h4>", unsafe_allow_html=True)
            st.dataframe(
                retards[["id_action", "pole", "action", "responsable", "date_limite", "progression"]].rename(columns={
                    "id_action": "ID", "pole": "Pôle", "action": "Action",
                    "responsable": "Responsable", "date_limite": "Échéance", "progression": "%"
                }),
                use_container_width=True, hide_index=True
            )

    # ── TAB 6 ─────────────────────────────────────────────────────────────────
    with tabs[5]:
        st.markdown(f"<h3 style='color:{COLORS['text']};'>Export des données</h3>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            csv_ei = ei.to_csv(index=False).encode("utf-8")
            st.download_button("Télécharger EI (CSV)", csv_ei, "ei_export.csv", "text/csv",
                               use_container_width=True)
        with col2:
            csv_ac = ac.to_csv(index=False).encode("utf-8")
            st.download_button("Télécharger Actions (CSV)", csv_ac, "actions_export.csv", "text/csv",
                               use_container_width=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f"<h4 style='color:{COLORS['text']};'>Import vos données réelles</h4>", unsafe_allow_html=True)
        uploaded = st.file_uploader("Charger un fichier EI (CSV ou Excel)", type=["csv", "xlsx"])
        if uploaded:
            try:
                if uploaded.name.endswith(".csv"):
                    df_up = pd.read_csv(uploaded)
                else:
                    df_up = pd.read_excel(uploaded)
                st.success(f"{len(df_up)} lignes importées.")
                st.dataframe(df_up.head(10), use_container_width=True)
            except Exception as e:
                st.error(f"Erreur d'import : {e}")
