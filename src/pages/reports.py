"""Audit Report Generator page."""

import streamlit as st

from src.components.charts import exposure_by_currency_chart, hedge_coverage_gauge
from src.services.analytics import AnalyticsEngine
from src.services.report_generator import ReportGenerator
from src.session import get_filtered_exposure, get_filtered_hedge


def render() -> None:
    st.markdown("## 📑 Audit Report Generator")
    st.caption("Executive Summary · Exception Report · Risk Matrix · Recommendations")

    exposure = get_filtered_exposure()
    hedge = get_filtered_hedge()

    if exposure.empty:
        st.warning("No exposure data loaded.")
        return

    prepared_by = st.session_state.get("prepared_by", "Treasury Analytics Team")
    report = ReportGenerator(exposure, hedge, prepared_by)

    st.markdown("### Executive Summary")
    summary = report.executive_summary()
    cols = st.columns(2)
    items = list(summary.items())
    mid = len(items) // 2
    with cols[0]:
        for k, v in items[:mid]:
            st.markdown(f"**{k}:** {v}")
    with cols[1]:
        for k, v in items[mid:]:
            st.markdown(f"**{k}:** {v}")

    st.markdown("### Exception Report")
    exceptions = report.exception_report()
    if exceptions.empty:
        st.success("No exceptions found.")
    else:
        st.dataframe(exceptions, use_container_width=True, hide_index=True)

    st.markdown("### Recommendations")
    for i, rec in enumerate(report.recommendations(), 1):
        st.markdown(f"{i}. {rec}")

    engine = AnalyticsEngine(exposure, hedge)
    kpis = engine.compute_kpis()
    col1, col2 = st.columns(2)
    with col1:
        exposure_by_currency_chart(engine.exposure_by_currency())
    with col2:
        hedge_coverage_gauge(kpis.hedge_ratio)

    st.markdown("### Export Report")
    col3, col4 = st.columns(2)
    with col3:
        excel_bytes = report.to_excel()
        st.download_button(
            "📥 Download Excel Report",
            excel_bytes,
            f"fx_shield_audit_{report.timestamp.strftime('%Y%m%d')}.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            type="primary",
        )
    with col4:
        pdf_bytes = report.to_pdf()
        if pdf_bytes:
            st.download_button(
                "📄 Download PDF Report",
                pdf_bytes,
                f"fx_shield_audit_{report.timestamp.strftime('%Y%m%d')}.pdf",
                "application/pdf",
                use_container_width=True,
            )
