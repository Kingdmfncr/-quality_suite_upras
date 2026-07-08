import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from data.demo_data import POLES, AGENTS

C_PRIMARY  = "#00C896"
C_SECONDARY= "#F5C842"
C_DANGER   = "#E85D5D"
C_WARNING  = "#F5A623"
C_BG       = "#F5F5F7"
C_SURF     = "#FFFFFF"
C_SURF2    = "#EDEDF2"
C_TEXT     = "#1D1D1F"
C_MUTED    = "#6E6E73"
C_BORDER   = "#E8E8ED"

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


def score_color(score):
    if score >= 80:
        return C_DANGER
    if score >= 60:
        return C_WARNING
    return C_PRIMARY


def render(fatigue_df, ei_df, pole_filtre, mois_range):
    st.markdown(f"<h2 style='color:{C_TEXT};'>Staff Fatigue Monitor</h2>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='color:{C_MUTED};'>Gestion du risque humain — analogie FRMS aviation "
        f"(Fatigue Risk Management System)</p>", unsafe_allow_html=True
    )

    fat = fatigue_df[fatigue_df["pole"].isin(pole_filtre)].copy()

    tabs = st.tabs(["Vue globale", "Par agent", "Par pole", "Alertes"])

    with tabs[0]:
        n_alerte   = len(fat[fat["alerte"]]["agent"].unique())
        n_critique = len(fat[fat["critique"]]["agent"].unique())
        score_moy  = round(fat["score_fatigue"].mean(), 1)
        heures_moy = round(fat["heures_7j"].mean(), 1)

        c1, c2, c3, c4 = st.columns(4)
        def kpi(col, label, val, unit="", color=None):
            c = color or C_PRIMARY
            col.markdown(
                f"<div style='background:{C_SURF};border:1px solid {C_BORDER};"
                f"border-radius:12px;padding:20px;text-align:center;'>"
                f"<div style='color:{C_MUTED};font-size:0.75rem;text-transform:uppercase;'>{label}</div>"
                f"<div style='color:{c};font-size:2rem;font-weight:700;margin:8px 0;'>{val}"
                f"<span style='font-size:1rem;'>{unit}</span></div>"
                f"</div>", unsafe_allow_html=True
            )
        kpi(c1, "Score fatigue moyen", score_moy, "/100")
        kpi(c2, "Agents en alerte", n_alerte, color=C_WARNING)
        kpi(c3, "Agents critiques", n_critique, color=C_DANGER)
        kpi(c4, "Heures moy / 7j", heures_moy, "h")

        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            bins_labels = ["0-20", "21-40", "41-60", "61-80", "81-100"]
            bins_colors = [C_PRIMARY, C_PRIMARY, C_SECONDARY, C_WARNING, C_DANGER]
            counts = pd.cut(fat["score_fatigue"], bins=[0, 20, 40, 60, 80, 100],
                            labels=bins_labels).value_counts().reindex(bins_labels).fillna(0)
            fig = go.Figure(go.Bar(x=bins_labels, y=counts.values, marker_color=bins_colors))
            fig.update_layout(title="Distribution des scores de fatigue", **CHART_DEFAULTS)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            evol = fat.groupby("semaine")["score_fatigue"].mean().reset_index().sort_values("semaine").tail(20)
            fig2 = go.Figure(go.Scatter(
                x=evol["semaine"], y=evol["score_fatigue"],
                mode="lines+markers",
                line=dict(color=C_SECONDARY, width=2),
                marker=dict(color=C_SECONDARY, size=6),
                fill="tozeroy", fillcolor="rgba(245,200,66,0.1)"
            ))
            fig2.add_hline(y=60, line_dash="dot", line_color=C_WARNING, annotation_text="Seuil alerte 60")
            fig2.add_hline(y=80, line_dash="dot", line_color=C_DANGER, annotation_text="Seuil critique 80")
            fig2.update_layout(title="Score fatigue moyen - 20 dernieres semaines", **CHART_DEFAULTS)
            st.plotly_chart(fig2, use_container_width=True)

    with tabs[1]:
        st.markdown(f"<h3 style='color:{C_TEXT};'>Profil fatigue par agent</h3>", unsafe_allow_html=True)
        agent_sel = st.selectbox("Selectionner un agent", sorted(fat["agent"].unique()))
        df_a = fat[fat["agent"] == agent_sel].sort_values("date").tail(60)

        score_actuel = int(df_a["score_fatigue"].iloc[-1]) if len(df_a) > 0 else 0
        heures_7j    = float(df_a["heures_7j"].iloc[-1]) if len(df_a) > 0 else 0
        nuits_7j     = int(df_a["nuits_7j"].iloc[-1]) if len(df_a) > 0 else 0

        col1, col2, col3 = st.columns(3)
        with col1:
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=score_actuel,
                title={"text": "Score fatigue actuel", "font": {"color": C_TEXT}},
                gauge={
                    "axis": {"range": [0, 100], "tickcolor": C_MUTED},
                    "bar": {"color": score_color(score_actuel)},
                    "steps": [
                        {"range": [0, 60],  "color": "#EDEDF2"},
                        {"range": [60, 80], "color": "#FFF3D6"},
                        {"range": [80, 100],"color": "#FFE5E5"},
                    ],
                    "threshold": {"line": {"color": C_DANGER, "width": 3}, "value": 80}
                },
                number={"font": {"color": score_color(score_actuel)}}
            ))
            fig_gauge.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                                    font=dict(color=C_TEXT),
                                    margin=dict(l=20, r=20, t=40, b=20))
            st.plotly_chart(fig_gauge, use_container_width=True)

        col2.metric("Heures / 7 derniers jours", str(heures_7j) + "h")
        col3.metric("Nuits / 7 derniers jours", nuits_7j)

        if score_actuel >= 80:
            c_alert = C_DANGER
            msg = "Niveau critique - repos obligatoire recommande avant prochaine garde."
        elif score_actuel >= 60:
            c_alert = C_WARNING
            msg = "Niveau alerte - surveiller la charge des prochains jours."
        else:
            c_alert = None
            msg = None

        if c_alert:
            st.markdown(
                f"<div style='background:{C_SURF2};border-left:4px solid {c_alert};"
                f"padding:12px 16px;border-radius:0 8px 8px 0;margin:8px 0;'>{msg}</div>",
                unsafe_allow_html=True
            )

        sc = score_color(score_actuel)
        fig3 = go.Figure()
        fig3.add_trace(go.Scatter(
            x=df_a["date"], y=df_a["score_fatigue"],
            mode="lines+markers", name="Score fatigue",
            line=dict(color=sc, width=2),
            fill="tozeroy", fillcolor="rgba(0,200,150,0.05)"
        ))
        fig3.add_hline(y=60, line_dash="dot", line_color=C_WARNING)
        fig3.add_hline(y=80, line_dash="dot", line_color=C_DANGER)
        fig3.update_layout(title=f"Evolution score fatigue - {agent_sel}", **CHART_DEFAULTS)
        st.plotly_chart(fig3, use_container_width=True)

    with tabs[2]:
        st.markdown(f"<h3 style='color:{C_TEXT};'>Fatigue par pole</h3>", unsafe_allow_html=True)

        pole_fat = fat.groupby("pole").agg(
            score_moy=("score_fatigue", "mean"),
            n_alerte=("alerte", "sum"),
            n_critique=("critique", "sum"),
        ).round(1).reset_index()

        fig4 = go.Figure(go.Bar(
            x=pole_fat["score_moy"], y=pole_fat["pole"],
            orientation="h",
            marker_color=[score_color(s) for s in pole_fat["score_moy"]],
            text=[str(s) for s in pole_fat["score_moy"]],
            textposition="outside"
        ))
        fig4.add_vline(x=60, line_dash="dot", line_color=C_WARNING, annotation_text="Seuil alerte")
        fig4.add_vline(x=80, line_dash="dot", line_color=C_DANGER, annotation_text="Seuil critique")
        fig4.update_layout(title="Score de fatigue moyen par pole", **CHART_DEFAULTS)
        st.plotly_chart(fig4, use_container_width=True)

        st.dataframe(pole_fat.rename(columns={
            "pole": "Pole", "score_moy": "Score moyen",
            "n_alerte": "Agents en alerte", "n_critique": "Agents critiques"
        }), use_container_width=True, hide_index=True)

    with tabs[3]:
        st.markdown(f"<h3 style='color:{C_TEXT};'>Agents necessitant une action</h3>", unsafe_allow_html=True)

        last_scores = fat.sort_values("date").groupby("agent").last().reset_index()
        critiques = last_scores[last_scores["critique"]].sort_values("score_fatigue", ascending=False)
        alertes   = last_scores[last_scores["alerte"] & ~last_scores["critique"]].sort_values("score_fatigue", ascending=False)

        if len(critiques) > 0:
            st.markdown(f"<h4 style='color:{C_DANGER};'>Niveau critique (score >= 80)</h4>", unsafe_allow_html=True)
            st.dataframe(
                critiques[["agent", "pole", "score_fatigue", "heures_7j", "nuits_7j"]].rename(columns={
                    "agent": "Agent", "pole": "Pole", "score_fatigue": "Score",
                    "heures_7j": "H/7j", "nuits_7j": "Nuits/7j"
                }),
                use_container_width=True, hide_index=True
            )

        if len(alertes) > 0:
            st.markdown(f"<h4 style='color:{C_WARNING};'>Niveau alerte (score 60-79)</h4>", unsafe_allow_html=True)
            st.dataframe(
                alertes[["agent", "pole", "score_fatigue", "heures_7j", "nuits_7j"]].rename(columns={
                    "agent": "Agent", "pole": "Pole", "score_fatigue": "Score",
                    "heures_7j": "H/7j", "nuits_7j": "Nuits/7j"
                }),
                use_container_width=True, hide_index=True
            )

        if len(critiques) == 0 and len(alertes) == 0:
            st.markdown(
                f"<div style='background:{C_SURF2};border-left:4px solid {C_PRIMARY};"
                f"padding:12px 16px;border-radius:0 8px 8px 0;'>"
                f"Aucun agent en situation de fatigue critique actuellement.</div>",
                unsafe_allow_html=True
            )
