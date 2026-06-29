"""FX Gain/Loss Recalculation page."""

import io

import streamlit as st

from src.components.charts import gain_loss_timeline, variance_chart
from src.components.tables import render_interactive_table
from src.services.gain_loss import GainLossEngine
from src.session import get_filtered_exposure


def render() -> None:
    st.markdown("## 📈 FX Gain / Loss Recalculation")
    st.caption("Historical FX · Closing Rate Restatement · Unrealized & Realized Gain/Loss")

    exposure = get_filtered_exposure()
    if exposure.empty:
        st.warning("No exposure data loaded.")
        return

    engine = GainLossEngine(exposure)
    results = engine.compute()
    st.session_state["gain_loss_results"] = results

    total_gl = results["Total G/L"].sum()
    unrealized = results["Unrealized G/L"].sum()
    realized = results["Realized G/L"].sum()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total G/L", f"${total_gl:,.2f}")
    col2.metric("Unrealized G/L", f"${unrealized:,.2f}")
    col3.metric("Realized G/L", f"${realized:,.2f}")

    st.markdown("### Recalculation Results")
    render_interactive_table(results, key="gain_loss")

    col4, col5 = st.columns(2)
    with col4:
        variance_chart(engine.variance_summary(results))
    with col5:
        gain_loss_timeline(engine.timeline(results))

    st.markdown("### Export")
    col6, col7 = st.columns(2)
    with col6:
        excel_buf = io.BytesIO()
        results.to_excel(excel_buf, index=False, engine="openpyxl")
        st.download_button("📥 Export Excel", excel_buf.getvalue(), "fx_gain_loss.xlsx",
                             "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                             use_container_width=True)
    with col7:
        from src.services.report_generator import ReportGenerator
        from src.session import get_filtered_hedge
        report = ReportGenerator(exposure, get_filtered_hedge(), st.session_state.get("prepared_by", ""))
        pdf_bytes = report.to_pdf()
        if pdf_bytes and pdf_bytes[:4] == b"%PDF":
            st.download_button("📄 Export PDF", pdf_bytes, "fx_gain_loss_report.pdf", "application/pdf",
                               use_container_width=True)
