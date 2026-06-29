"""Speculative exposure detection page."""

import plotly.express as px
import streamlit as st
from st_aggrid import AgGrid, GridOptionsBuilder

from src.analytics.risk_detection import RiskDetector
from src.ui.components import get_filtered_data, plotly_config


def render():
    st.markdown("### Speculative Exposure Detection")
    exp, hed = get_filtered_data()

    if exp.empty:
        st.warning("No exposure data available.")
        return

    detector = RiskDetector(exp, hed)
    alerts = detector.detect()
    matrix = detector.risk_matrix()

    if alerts.empty:
        st.success("No risk alerts detected. Portfolio appears within policy parameters.")
    else:
        critical = (alerts["Severity"] == "Critical").sum()
        medium = (alerts["Severity"] == "Medium").sum()
        low = (alerts["Severity"] == "Low").sum()

        c1, c2, c3 = st.columns(3)
        c1.metric("Critical", critical, delta_color="inverse")
        c2.metric("Medium", medium)
        c3.metric("Low", low)

        st.markdown("#### Risk Alerts Panel")
        gb = GridOptionsBuilder.from_dataframe(alerts)
        gb.configure_pagination(enabled=True, paginationPageSize=15)
        for col in alerts.columns:
            gb.configure_column(col, filterable=True, sortable=True, wrapText=True)
        AgGrid(alerts, gridOptions=gb.build(), height=400, theme="balham")

    if not matrix.empty:
        st.markdown("#### Risk Matrix")
        fig = px.scatter(
            matrix, x="Coverage %", y="Unhedged Exposure", size="Unhedged Exposure",
            color="Severity", hover_name="Currency", title="Risk Matrix",
            color_discrete_map={"Critical": "#EF4444", "Medium": "#F59E0B", "Low": "#10B981"},
        )
        fig.update_layout(**plotly_config())
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Rules Engine")
    st.markdown("""
    | Rule | Severity |
    |------|----------|
    | Exposure without underlying hedge | Critical |
    | Over-hedging (>115% of exposure) | Medium |
    | Under-hedging (<60% coverage) | Medium |
    | Policy limit violation | Critical |
    | Contract mismatch (no exposure) | Low |
    """)
