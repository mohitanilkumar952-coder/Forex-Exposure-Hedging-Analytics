"""MTM accounting and hedge effectiveness page."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from st_aggrid import AgGrid, GridOptionsBuilder

from src.analytics.mtm import MTMAnalyzer
from src.ui.components import get_filtered_data, plotly_config, status_badge


def render():
    st.markdown("### MTM Accounting & Hedge Effectiveness")
    exp, hed = get_filtered_data()

    if exp.empty:
        st.warning("No exposure data available.")
        return

    mtm = MTMAnalyzer(exp, hed)
    eff = mtm.effectiveness()
    mtm_df = mtm.compute_mtm()
    variance = mtm.variance_chart_data()

    traffic = {"Green": "🟢", "Amber": "🟡", "Red": "🔴"}
    st.markdown(
        f"### Effectiveness: {traffic.get(eff['status'], '')} {eff['label']} "
        f"{status_badge(eff['status'])}",
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Effectiveness Ratio", f"{eff['effectiveness_ratio']:.1f}%")
    c2.metric("Total MTM", f"${eff['total_mtm']:,.0f}")
    c3.metric("Accounting Adjustment", f"${eff['accounting_adjustment']:,.0f}")
    c4.metric("Status", eff["label"])

    layout = plotly_config()
    c5, c6 = st.columns(2)

    with c5:
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=eff["effectiveness_ratio"],
            title={"text": "Hedge Effectiveness"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#2E5BFF"},
                "steps": [
                    {"range": [0, 60], "color": "rgba(239,68,68,0.4)"},
                    {"range": [60, 80], "color": "rgba(245,158,11,0.4)"},
                    {"range": [80, 100], "color": "rgba(16,185,129,0.4)"},
                ],
                "threshold": {"line": {"color": "white", "width": 2}, "value": 80},
            },
        ))
        fig.update_layout(**layout, height=350)
        st.plotly_chart(fig, use_container_width=True)

    with c6:
        if not variance.empty:
            fig = px.bar(variance, x="Currency", y="MTM Value", title="MTM Variance by Currency",
                         color="MTM Value", color_continuous_scale="RdYlGn")
            fig.update_layout(**layout)
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### MTM Detail")
    if not mtm_df.empty:
        gb = GridOptionsBuilder.from_dataframe(mtm_df)
        gb.configure_pagination(enabled=True, paginationPageSize=15)
        AgGrid(mtm_df, gridOptions=gb.build(), height=350, theme="balham")

    st.markdown("""
    **Traffic Lights:** 🟢 Green = Effective (≥80%) | 🟡 Amber = Review (60–80%) | 🔴 Red = Failed (<60%)
    """)
