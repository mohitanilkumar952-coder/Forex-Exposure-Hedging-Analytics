"""Hedge Verification page."""

import streamlit as st

from src.components.tables import render_interactive_table
from src.services.hedge_verification import HedgeVerificationEngine
from src.session import get_filtered_exposure, get_filtered_hedge


def render() -> None:
    st.markdown("## 🛡 Hedge Verification Engine")
    st.caption("Validates contract ↔ underlying match, date overlap, currency consistency, and notional sufficiency")

    exposure = get_filtered_exposure()
    hedge = get_filtered_hedge()

    if hedge.empty:
        st.warning("No hedge contract data loaded. Please import hedge contracts first.")
        return

    engine = HedgeVerificationEngine(exposure, hedge)
    results = engine.verify_all()
    st.session_state["verification_results"] = results

    valid = results["Status"].str.contains("Valid").sum() if not results.empty else 0
    partial = results["Status"].str.contains("Partial").sum() if not results.empty else 0
    invalid = results["Status"].str.contains("Invalid").sum() if not results.empty else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("✔ Valid", valid)
    col2.metric("⚠ Partial Match", partial)
    col3.metric("✖ Invalid", invalid)

    st.markdown("### Verification Results")
    render_interactive_table(results, key="verification")
