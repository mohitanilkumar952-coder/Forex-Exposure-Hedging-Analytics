"""MTM Accounting & Hedge Effectiveness page."""

import streamlit as st

from src.components.charts import effectiveness_gauge, variance_chart
from src.components.tables import render_interactive_table
from src.services.gain_loss import GainLossEngine
from src.services.mtm import MTMEngine
from src.session import get_filtered_exposure, get_filtered_hedge


def render() -> None:
    st.markdown("## 📊 MTM Accounting & Hedge Effectiveness")
    st.caption("Mark-to-Market · Effectiveness Ratio · Accounting Adjustments · Traffic Lights")

    exposure = get_filtered_exposure()
    hedge = get_filtered_hedge()

    if exposure.empty:
        st.warning("No exposure data loaded.")
        return

    engine = MTMEngine(exposure, hedge)
    results = engine.compute()
    st.session_state["mtm_results"] = results

    overall_eff = engine.effectiveness_gauge_value(results)

    col1, col2 = st.columns(2)
    with col1:
        effectiveness_gauge(overall_eff)
    with col2:
        if not results.empty:
            variance_data = results.rename(columns={"Mark-to-Market": "Unrealized G/L", "Accounting Adjustment": "Realized G/L"})
            variance_chart(variance_data[["Currency", "Unrealized G/L", "Realized G/L"]])

    st.markdown("### MTM Analysis")
    st.caption("🟢 Effective · 🟡 Review · 🔴 Failed")
    render_interactive_table(results, key="mtm_analysis")

    total_mtm = results["Mark-to-Market"].sum() if not results.empty else 0
    total_adj = results["Accounting Adjustment"].sum() if not results.empty else 0
    col3, col4 = st.columns(2)
    col3.metric("Total Mark-to-Market", f"${total_mtm:,.2f}")
    col4.metric("Total Adjustments", f"${total_adj:,.2f}")
