"""Forex exposure analysis page."""

import plotly.express as px
import streamlit as st
from st_aggrid import AgGrid, GridOptionsBuilder

from src.analytics.exposure import ExposureAnalyzer
from src.ui.components import get_filtered_data, plotly_config


def render():
    st.markdown("### Forex Exposure Analysis")
    exp, hed = get_filtered_data()

    if exp.empty:
        st.warning("No exposure data available. Import data first.")
        return

    analyzer = ExposureAnalyzer(exp, hed)
    summary = analyzer.compute_summary()
    detail = analyzer.detail_table()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Exposure", f"${summary['total_exposure']:,.0f}")
    c2.metric("Coverage", f"{summary['hedge_ratio']:.1f}%")
    c3.metric("Unhedged", f"${summary['unhedged_exposure']:,.0f}")
    c4.metric("Breach Rate", f"{summary['breach_pct']:.1f}%")

    st.markdown("#### Currency Exposure Summary")
    if not detail.empty:
        gb = GridOptionsBuilder.from_dataframe(detail)
        gb.configure_pagination(enabled=True, paginationPageSize=10)
        for col in detail.columns:
            gb.configure_column(col, filterable=True, sortable=True)
        AgGrid(detail, gridOptions=gb.build(), height=350, theme="balham")

    st.markdown("#### Currency Drill-Down")
    currencies = detail["Currency"].tolist() if not detail.empty else []
    selected = st.selectbox("Select Currency", currencies) if currencies else None

    if selected:
        drill = analyzer.entity_drilldown(selected)
        st.dataframe(drill, use_container_width=True)

        fig = px.pie(
            detail, values="Unhedged Exposure", names="Currency",
            title="Unhedged Exposure Distribution", hole=0.4,
            color_discrete_sequence=px.colors.sequential.Blues_r,
        )
        fig.update_layout(**plotly_config())
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Risk Scoring Legend")
    st.markdown("🟢 **Low** — Unhedged ratio ≤ 25%  |  🟡 **Medium** — 25–60%  |  🔴 **Critical** — > 60%")
