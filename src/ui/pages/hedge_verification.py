"""Hedge verification engine page."""

import streamlit as st
from st_aggrid import AgGrid, GridOptionsBuilder

from src.analytics.hedge_verification import HedgeVerifier
from src.ui.components import get_filtered_data


def render():
    st.markdown("### Hedge Verification Engine")
    exp, hed = get_filtered_data()

    if exp.empty or hed.empty:
        st.warning("Both exposure and hedge data are required for verification.")
        return

    verifier = HedgeVerifier(exp, hed)
    results = verifier.verify()
    counts = verifier.summary_counts(results)

    c1, c2, c3 = st.columns(3)
    c1.metric("✔ Valid", counts["valid"])
    c2.metric("⚠ Partial Match", counts["partial"])
    c3.metric("✖ Invalid", counts["invalid"])

    st.markdown("#### Verification Results")
    if not results.empty:
        gb = GridOptionsBuilder.from_dataframe(results)
        gb.configure_pagination(enabled=True, paginationPageSize=15)
        for col in results.columns:
            gb.configure_column(col, filterable=True, sortable=True, wrapText=True)
        AgGrid(results, gridOptions=gb.build(), height=450, theme="balham")
    else:
        st.info("No verification results.")

    st.markdown("#### Validation Rules")
    st.markdown("""
    - **Contract ↔ Underlying Match** — Hedge currency must match exposure currency
    - **Date Overlap** — Contract period must overlap exposure dates
    - **Currency Consistency** — Cross-currency mismatches flagged
    - **Notional Sufficiency** — Variance > 5% triggers partial match; > 15% triggers over/under-hedge flag
    """)
