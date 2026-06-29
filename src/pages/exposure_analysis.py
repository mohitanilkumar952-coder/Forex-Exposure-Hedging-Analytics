"""Forex Exposure Analysis page."""

import streamlit as st

from src.components.charts import exposure_by_currency_chart
from src.components.tables import render_interactive_table
from src.services.analytics import AnalyticsEngine
from src.session import get_filtered_exposure, get_filtered_hedge


def render() -> None:
    st.markdown("## 💱 Forex Exposure Analysis")

    exposure = get_filtered_exposure()
    hedge = get_filtered_hedge()

    if exposure.empty:
        st.warning("No exposure data loaded. Please import data first.")
        return

    engine = AnalyticsEngine(exposure, hedge)
    analysis = engine.exposure_analysis_table()
    st.session_state["analysis_results"] = analysis

    kpis = engine.compute_kpis()
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Exposure", f"${kpis.total_exposure:,.0f}")
    col2.metric("Coverage %", f"{kpis.hedge_ratio:.1f}%")
    breach_pct = (kpis.policy_breaches / len(exposure) * 100) if len(exposure) > 0 else 0
    col3.metric("Breach %", f"{breach_pct:.1f}%")

    st.markdown("### Exposure Analysis Table")
    st.caption("Unhedged Exposure = Total Exposure − Covered Amount | Risk: 🟢 Low · 🟡 Medium · 🔴 Critical")
    render_interactive_table(analysis, key="exposure_analysis")

    selected = st.selectbox("Currency Drill-Down", ["All"] + list(exposure["Currency"].unique()))
    if selected != "All":
        filtered = exposure[exposure["Currency"] == selected]
        st.markdown(f"#### {selected} Transactions")
        render_interactive_table(filtered, key=f"drill_{selected}")

    st.markdown("### Exposure by Currency")
    exposure_by_currency_chart(engine.exposure_by_currency())
