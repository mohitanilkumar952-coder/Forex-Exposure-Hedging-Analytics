"""Speculative Exposure Detection page."""

import streamlit as st

from src.components.tables import render_styled_dataframe
from src.services.risk_detection import RiskDetectionEngine
from src.session import get_filtered_exposure, get_filtered_hedge


def render() -> None:
    st.markdown("## 🚨 Speculative Exposure Detection")
    st.caption("Rules Engine: Over-hedging · Under-hedging · Policy violations · Contract mismatch")

    exposure = get_filtered_exposure()
    hedge = get_filtered_hedge()

    if exposure.empty and hedge.empty:
        st.warning("No data loaded.")
        return

    engine = RiskDetectionEngine(exposure, hedge)
    alerts = engine.detect_all()
    alert_df = engine.to_dataframe(alerts)
    st.session_state["risk_alerts"] = alert_df

    critical = sum(1 for a in alerts if a.severity.value == "Critical")
    medium = sum(1 for a in alerts if a.severity.value == "Medium")
    low = sum(1 for a in alerts if a.severity.value == "Low")

    col1, col2, col3 = st.columns(3)
    col1.metric("🔴 Critical", critical)
    col2.metric("🟡 Medium", medium)
    col3.metric("🟢 Low", low)

    st.markdown("### Risk Alerts Panel")
    if alert_df.empty:
        st.success("No risk alerts detected. All exposures within policy parameters.")
    else:
        severity_filter = st.multiselect("Filter by Severity", ["Critical", "Medium", "Low"], default=["Critical", "Medium", "Low"])
        filtered = alert_df[alert_df["Severity"].isin(severity_filter)]
        render_styled_dataframe(filtered)

    st.markdown("### Active Rules")
    for rule in RiskDetectionEngine.RULES:
        st.markdown(f"- {rule}")
