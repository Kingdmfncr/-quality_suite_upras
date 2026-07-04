import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from data.demo_data import POLES, CATEGORIES_CAUSES, AGENTS, TYPES_EI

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

WHYS = ["Pourquoi 1", "Pourquoi 2", "Pourquoi 3", "Pourquoi 4", "Pourquoi 5"]


def render(rca_df, ei_df, pole_filtre, mois_range):
    st.markdown(f"<h2 style='color:{C_TEXT};'>RCA Assistant</h2>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='color:{C_MUTED};'>Analyse des causes racines - analogie BEA aviation "
        f"(Bureau d'Enquetes et d'Analyses), methode 5 Pourquoi</p>", unsafe_allow_html=True
    )

    rca = rca_df[rca_df["pole"].isin(pole_filtre)].copy() if len(rca_df) > 0 else rca_df

    tabs = st.tabs(["Tableau de bord RCA", "Detail analyse", "Arbre des causes", "Nouvelle RCA"])

    with tabs[0]:
        n_total    = len(rca)
        n_finalise = len(rca[rca["statut_rca"] == "Finalise"]) if n_total > 0 else 0
        n_valide   = len(rca[rca["statut_rca"] == "Valide"]) if n_total > 0 else 0
        n_encours  = len(rca[rca["statut_rca"] == "En cours"]) if n_total > 0 else 0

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
        kpi(c1, "RCA au total", n_total)
        kpi(c2, "En cours", n_encours, C_WARNING)
        kpi(c3, "Finalisees", n_finalise, C_SECONDARY)
        kpi(c4, "Validees direction", n_valide, C_PRIMARY)

        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            if n_total > 0:
                statut_counts = rca["statut_rca"].value_counts()
                fig = go.Figure(go.Pie(
                    labels=statut_counts.index.tolist(), values=statut_counts.values,
                    hole=0.55,
                    marker_colors=[C_WARNING, C_SECONDARY, C_PRIMARY]
                ))
                fig.update_layout(title="Statut des RCA", **CHART_DEFAULTS)
                st.plotly_chart(fig, use_container_width=True)

        with col2:
            if n_total > 0:
                cause_counts = rca["cause_racine"].value_counts().reset_index()
                cause_counts.columns = ["cause", "n"]
                fig2 = go.Figure(go.Bar(
                    x=cause_counts["n"], y=cause_counts["cause"],
                    orientation="h", marker_color=C_SECONDARY
                ))
                fig2.update_layout(title="Causes racines identifiees (EIG)", **CHART_DEFAULTS)
                st.plotly_chart(fig2, use_container_width=True)

        if n_total > 0:
            st.dataframe(
                rca[["id_rca", "pole", "type_ei", "statut_rca", "cause_racine", "responsable", "date_limite"]].rename(columns={
                    "id_rca": "RCA", "pole": "Pole", "type_ei": "Type EI",
                    "statut_rca": "Statut", "cause_racine": "Cause racine",
                    "responsable": "Responsable", "date_limite": "Echeance"
                }),
                use_container_width=True, hide_index=True
            )

    with tabs[1]:
        st.markdown(f"<h3 style='color:{C_TEXT};'>Detail d'une analyse RCA</h3>", unsafe_allow_html=True)

        if len(rca) == 0:
            st.info("Aucune RCA disponible pour les poles selectionnes.")
        else:
            rca_sel = st.selectbox("Selectionner une RCA", rca["id_rca"].tolist())
            row = rca[rca["id_rca"] == rca_sel].iloc[0]

            st.markdown(
                f"<div style='background:{C_SURF};border:1px solid {C_BORDER};"
                f"border-radius:12px;padding:20px;margin-bottom:16px;'>"
                f"<div style='display:grid;grid-template-columns:1fr 1fr;gap:12px;'>"
                f"<div><span style='color:{C_MUTED};font-size:0.75rem;'>POLE</span><br>"
                f"<strong style='color:{C_TEXT};'>{row['pole']}</strong></div>"
                f"<div><span style='color:{C_MUTED};font-size:0.75rem;'>TYPE EI</span><br>"
                f"<strong style='color:{C_TEXT};'>{row['type_ei']}</strong></div>"
                f"<div><span style='color:{C_MUTED};font-size:0.75rem;'>CAUSE RACINE</span><br>"
                f"<strong style='color:{C_DANGER};'>{row['cause_racine']}</strong></div>"
                f"<div><span style='color:{C_MUTED};font-size:0.75rem;'>STATUT</span><br>"
                f"<strong style='color:{C_SECONDARY};'>{row['statut_rca']}</strong></div>"
                f"</div></div>",
                unsafe_allow_html=True
            )

            st.markdown(f"<h4 style='color:{C_SECONDARY};'>Methode des 5 Pourquoi</h4>", unsafe_allow_html=True)
            why_fields = ["why1", "why2", "why3", "why4", "why5"]
            for i, (label, field) in enumerate(zip(WHYS, why_fields)):
                border_c = C_DANGER if i == 4 else C_BORDER
                arrow = "->" if i < 4 else ">>"
                st.markdown(
                    f"<div style='background:{C_SURF2};border-left:3px solid {border_c};"
                    f"padding:10px 16px;margin:4px 0;border-radius:0 8px 8px 0;'>"
                    f"<span style='color:{C_MUTED};font-size:0.75rem;'>{arrow} {label}</span><br>"
                    f"<span style='color:{C_TEXT};'>{row[field]}</span></div>",
                    unsafe_allow_html=True
                )

            resp = row['responsable']
            lim  = row['date_limite']
            act  = row['action_principale']
            st.markdown(
                f"<div style='background:{C_SURF};border-left:4px solid {C_PRIMARY};"
                f"padding:12px 16px;border-radius:0 8px 8px 0;margin-top:12px;'>"
                f"<strong style='color:{C_PRIMARY};'>Action principale :</strong>"
                f"<br><span style='color:{C_TEXT};'>{act}</span>"
                f"<br><span style='color:{C_MUTED};font-size:0.8rem;'>"
                f"Responsable : {resp} - Echeance : {lim}</span></div>",
                unsafe_allow_html=True
            )

    with tabs[2]:
        st.markdown(f"<h3 style='color:{C_TEXT};'>Arbre des causes - agrege</h3>", unsafe_allow_html=True)
        st.markdown(
            f"<p style='color:{C_MUTED};'>Frequence des causes identifiees dans toutes les RCA - "
            f"les facteurs systemiques emergent.</p>", unsafe_allow_html=True
        )

        if len(rca) == 0:
            st.info("Aucune donnee disponible.")
        else:
            all_causes = []
            for _, row in rca.iterrows():
                causes = [c.strip() for c in str(row["causes_identifiees"]).split(",") if c.strip()]
                all_causes.extend(causes)

            cause_series = pd.Series(all_causes).value_counts().reset_index()
            cause_series.columns = ["cause", "n"]

            col1, col2 = st.columns([2, 1])
            with col1:
                max_n = cause_series["n"].max() if len(cause_series) > 0 else 0
                fig3 = go.Figure(go.Bar(
                    x=cause_series["cause"], y=cause_series["n"],
                    marker_color=[C_DANGER if n == max_n else C_PRIMARY for n in cause_series["n"]],
                    text=cause_series["n"], textposition="outside"
                ))
                fig3.update_layout(title="Frequence des causes (toutes RCA)", **CHART_DEFAULTS)
                st.plotly_chart(fig3, use_container_width=True)

            with col2:
                top_cause = cause_series.iloc[0]["cause"] if len(cause_series) > 0 else "-"
                top_n     = cause_series.iloc[0]["n"] if len(cause_series) > 0 else 0
                pct = round(top_n / max(len(rca), 1) * 100)
                st.markdown(
                    f"<div style='background:{C_SURF};border:1px solid {C_DANGER};"
                    f"border-radius:12px;padding:24px;text-align:center;margin-top:40px;'>"
                    f"<div style='color:{C_MUTED};font-size:0.75rem;text-transform:uppercase;'>Cause dominante</div>"
                    f"<div style='color:{C_DANGER};font-size:1.2rem;font-weight:700;margin:12px 0;'>{top_cause}</div>"
                    f"<div style='color:{C_TEXT};font-size:2rem;font-weight:700;'>{pct}%</div>"
                    f"<div style='color:{C_MUTED};font-size:0.8rem;'>des EIG analyses</div>"
                    f"</div>", unsafe_allow_html=True
                )

    with tabs[3]:
        st.markdown(f"<h3 style='color:{C_TEXT};'>Initier une nouvelle RCA</h3>", unsafe_allow_html=True)

        eig_list = ei_df[ei_df["gravite"].isin(["EIG", "Grave"])][["id", "pole", "type_ei", "date"]].sort_values("date", ascending=False)

        with st.form("form_rca"):
            col1, col2 = st.columns(2)
            with col1:
                ei_sel = st.selectbox("EI associe", eig_list["id"].tolist() if len(eig_list) > 0 else ["-"])
                pole_rca = st.selectbox("Pole", POLES)
                type_ei_rca = st.selectbox("Type d'EI", TYPES_EI)
                responsable_rca = st.selectbox("Responsable RCA", AGENTS)
            with col2:
                cause_r = st.selectbox("Cause racine probable", CATEGORIES_CAUSES)
                date_lim = st.date_input("Echeance")

            st.markdown(f"<h4 style='color:{C_SECONDARY};'>5 Pourquoi</h4>", unsafe_allow_html=True)
            why_vals = []
            for label in WHYS:
                why_vals.append(st.text_input(label, placeholder=f"Repondre a : {label}"))

            action_rca = st.text_area("Action corrective principale", height=80)
            submitted = st.form_submit_button("Creer la RCA", type="primary")
            if submitted:
                st.success("RCA creee et assignee. Notification envoyee au responsable.")
