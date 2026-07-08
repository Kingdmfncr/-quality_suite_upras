import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from data.demo_data import POLES, TYPES_NEARMISS, CATEGORIES_CAUSES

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

GRAVITE_POT_COLORS = {
    "Faible":  C_PRIMARY,
    "Moderee": C_SECONDARY,
    "Elevee":  C_DANGER,
}


def render(nm_df, ei_df, pole_filtre, mois_range):
    st.markdown(f"<h2 style='color:{C_TEXT};'>Near-Miss et Checklist</h2>", unsafe_allow_html=True)
    st.markdown(
        f"<p style='color:{C_MUTED};'>Signaux faibles avant l'incident - analogie ASRS aviation</p>",
        unsafe_allow_html=True
    )

    nm = nm_df[
        nm_df["pole"].isin(pole_filtre) &
        (nm_df["mois"] >= mois_range[0]) &
        (nm_df["mois"] <= mois_range[1])
    ].copy()

    ei_filt = ei_df[
        ei_df["pole"].isin(pole_filtre) &
        (ei_df["mois"] >= mois_range[0]) &
        (ei_df["mois"] <= mois_range[1])
    ].copy()

    tabs = st.tabs(["Vue d'ensemble", "Signaux faibles", "Checklists", "Nouveau signalement"])

    with tabs[0]:
        total_nm = len(nm)
        n_eleve  = len(nm[nm["gravite_potentielle"] == "Elevee"]) if "Elevee" in nm["gravite_potentielle"].values else len(nm[nm["gravite_potentielle"] == "Elevée"])
        ratio    = round(total_nm / max(len(ei_filt), 1), 1)
        anon_pct = round(len(nm[nm["anonyme"]]) / max(total_nm, 1) * 100, 1)

        c1, c2, c3, c4 = st.columns(4)
        def kpi(col, label, val, unit="", color=None):
            c = color or C_PRIMARY
            col.markdown(
                f"<div style='background:{C_SURF};border:1px solid {C_BORDER};"
                f"border-radius:12px;padding:20px;text-align:center;'>"
                f"<div style='color:{C_MUTED};font-size:0.75rem;text-transform:uppercase;letter-spacing:1px;'>{label}</div>"
                f"<div style='color:{c};font-size:2rem;font-weight:700;margin:8px 0;'>{val}"
                f"<span style='font-size:1rem;'>{unit}</span></div>"
                f"</div>", unsafe_allow_html=True
            )
        kpi(c1, "Near-Miss signales", total_nm)
        kpi(c2, "Gravite potentielle elevee", n_eleve, color=C_DANGER)
        kpi(c3, "Ratio NM / EI", ratio, "x")
        kpi(c4, "Signalements anonymes", anon_pct, "%")

        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            evol_nm = nm.groupby("mois").size().reset_index(name="nm")
            evol_ei = ei_filt.groupby("mois").size().reset_index(name="ei")
            evol = evol_nm.merge(evol_ei, on="mois", how="outer").fillna(0).sort_values("mois")
            fig = go.Figure()
            fig.add_trace(go.Bar(name="Near-Miss", x=evol["mois"], y=evol["nm"],
                                 marker_color=C_SECONDARY, opacity=0.8))
            fig.add_trace(go.Bar(name="EI declares", x=evol["mois"], y=evol["ei"],
                                 marker_color=C_DANGER, opacity=0.8))
            fig.update_layout(barmode="group", title="NM vs EI par mois", **CHART_DEFAULTS)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            cause_count = nm["cause_racine"].value_counts().reset_index()
            cause_count.columns = ["cause", "n"]
            fig2 = go.Figure(go.Bar(x=cause_count["n"], y=cause_count["cause"],
                                    orientation="h", marker_color=C_PRIMARY))
            fig2.update_layout(title="Causes racines identifiees", **CHART_DEFAULTS)
            st.plotly_chart(fig2, use_container_width=True)

        if ratio < 3:
            st.markdown(
                f"<div style='background:{C_SURF2};border-left:4px solid {C_WARNING};"
                f"padding:12px 16px;border-radius:0 8px 8px 0;margin:8px 0;'>"
                f"Ratio NM/EI = {ratio}x - en aviation, ce ratio est de 10x minimum. "
                f"La culture de signalement est a renforcer.</div>",
                unsafe_allow_html=True
            )

    with tabs[1]:
        st.markdown(f"<h3 style='color:{C_TEXT};'>Signaux faibles par pole</h3>", unsafe_allow_html=True)
        st.markdown(
            f"<p style='color:{C_MUTED};'>Un pole avec beaucoup de near-miss a gravite elevee "
            f"est une zone a risque avant que l'EI grave arrive.</p>", unsafe_allow_html=True
        )

        # Normalise gravite values
        nm_plot = nm.copy()
        nm_plot["gravite_norm"] = nm_plot["gravite_potentielle"].replace(
            {"Élevée": "Elevee", "Modérée": "Moderee", "Faible": "Faible"}
        )
        grav_labels = ["Faible", "Moderee", "Elevee"]
        grav_colors = [C_PRIMARY, C_SECONDARY, C_DANGER]

        pole_nm = nm_plot.groupby(["pole", "gravite_norm"]).size().unstack(fill_value=0)
        for g in grav_labels:
            if g not in pole_nm.columns:
                pole_nm[g] = 0

        fig3 = go.Figure()
        for g, gc in zip(grav_labels, grav_colors):
            fig3.add_trace(go.Bar(name=g, x=pole_nm.index, y=pole_nm[g], marker_color=gc))
        fig3.update_layout(barmode="stack", title="Near-Miss par pole et gravite potentielle", **CHART_DEFAULTS)
        st.plotly_chart(fig3, use_container_width=True)

        pole_eleve = nm_plot[nm_plot["gravite_norm"] == "Elevee"].groupby("pole").size().sort_values(ascending=False)
        if len(pole_eleve) > 0:
            top_pole = pole_eleve.index[0]
            top_n = pole_eleve.iloc[0]
            st.markdown(
                f"<div style='background:{C_SURF2};border-left:4px solid {C_DANGER};"
                f"padding:12px 16px;border-radius:0 8px 8px 0;margin:8px 0;'>"
                f"Zone prioritaire : <strong>{top_pole}</strong> - {top_n} near-miss a gravite elevee</div>",
                unsafe_allow_html=True
            )

        heat = nm_plot.groupby(["type", "pole"]).size().unstack(fill_value=0)
        fig4 = go.Figure(go.Heatmap(
            z=heat.values, x=heat.columns.tolist(), y=heat.index.tolist(),
            colorscale=[[0, "#FFFFFF"], [0.5, C_SECONDARY], [1, C_DANGER]],
            text=heat.values, texttemplate="%{text}", showscale=True
        ))
        fig4.update_layout(title="Type de near-miss x Pole", **CHART_DEFAULTS)
        st.plotly_chart(fig4, use_container_width=True)

    with tabs[2]:
        st.markdown(f"<h3 style='color:{C_TEXT};'>Checklist pre-acte (OMS)</h3>", unsafe_allow_html=True)
        from data.demo_data import generate_checklists
        cl_df = generate_checklists()
        cl_filt = cl_df[cl_df["pole"].isin(pole_filtre)]

        taux_global    = round(cl_filt["taux_completion"].mean(), 1)
        n_non_conforme = len(cl_filt[~cl_filt["conforme"]])

        col1, col2, col3 = st.columns(3)
        col1.metric("Checklists realisees", len(cl_filt))
        col2.metric("Taux completion moyen", str(taux_global) + "%")
        col3.metric("Non conformes", n_non_conforme)

        pole_cl = cl_filt.groupby("pole")["taux_completion"].mean().round(1).reset_index()
        fig5 = go.Figure(go.Bar(
            x=pole_cl["taux_completion"], y=pole_cl["pole"],
            orientation="h",
            marker_color=[C_PRIMARY if t >= 95 else C_WARNING if t >= 80 else C_DANGER
                          for t in pole_cl["taux_completion"]],
            text=[str(t) + "%" for t in pole_cl["taux_completion"]],
            textposition="outside"
        ))
        fig5.add_vline(x=100, line_dash="dot", line_color=C_SECONDARY,
                       annotation_text="Objectif 100%")
        fig5.update_layout(title="Taux de completion checklist OMS par pole", **CHART_DEFAULTS)
        st.plotly_chart(fig5, use_container_width=True)

        if n_non_conforme > 0:
            st.markdown(f"<h4 style='color:{C_WARNING};'>Checklists incompletes</h4>", unsafe_allow_html=True)
            st.dataframe(
                cl_filt[~cl_filt["conforme"]][["id", "date", "pole", "operateur",
                                               "items_valides", "items_total", "taux_completion"]],
                use_container_width=True, hide_index=True
            )

    with tabs[3]:
        st.markdown(f"<h3 style='color:{C_TEXT};'>Declarer un near-miss</h3>", unsafe_allow_html=True)
        st.markdown(
            f"<div style='background:{C_SURF2};border-left:4px solid {C_PRIMARY};"
            f"padding:12px 16px;border-radius:0 8px 8px 0;margin:8px 0;'>"
            f"Le signalement est confidentiel. L'anonymat est garanti si coche. "
            f"Aucune sanction ne peut resulter d'un signalement de bonne foi.</div>",
            unsafe_allow_html=True
        )

        with st.form("form_nearmiss"):
            col1, col2 = st.columns(2)
            with col1:
                pole_nm_new = st.selectbox("Pole", POLES)
                type_nm_new = st.selectbox("Type de near-miss", TYPES_NEARMISS)
                gravite_pot = st.select_slider("Gravite potentielle", ["Faible", "Moderee", "Elevee"])
            with col2:
                cause_new   = st.selectbox("Cause racine identifiee", CATEGORIES_CAUSES)
                anonyme_new = st.checkbox("Signalement anonyme", value=True)
                desc_new    = st.text_area("Description (facultatif)", height=100)

            submitted = st.form_submit_button("Enregistrer le signalement", type="primary")
            if submitted:
                st.success("Signalement enregistre. Merci pour votre vigilance.")
