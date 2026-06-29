"""Audit report generator page."""

import plotly.express as px
import streamlit as st

from src.analytics.exposure import ExposureAnalyzer
from src.reports.audit_report import AuditReportGenerator
from src.ui.components import get_filtered_data, plotly_config


def render():
    st.markdown("### Audit Report Generator")
    exp, hed = get_filtered_data()

    if exp.empty:
        st.warning("Import data to generate audit reports.")
        return

    prepared_by = st.text_input("Prepared By", value="Treasury Analytics Team")
    generator = AuditReportGenerator(exp, hed, prepared_by)
    summary = generator.executive_summary()
    exceptions = generator.exception_report()
    matrix = generator.risk_matrix() if hasattr(generator, "risk_matrix") else None

    from src.analytics.risk_detection import RiskDetector
    matrix = RiskDetector(exp, hed).risk_matrix()

    st.markdown("#### Executive Summary")
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Exposure", f"${summary['total_exposure']:,.0f}")
    c2.metric("Hedge Ratio", f"{summary['hedge_ratio']:.1f}%")
    c3.metric("Alerts", summary["alert_count"])

    st.markdown(f"**Effectiveness:** {summary['effectiveness']:.1f}% — {summary['effectiveness_status']}")
    st.markdown(f"**Generated:** {summary['generated_at']}")

    st.markdown("#### Recommendations")
    for i, rec in enumerate(summary["recommendations"], 1):
        st.markdown(f"{i}. {rec}")

    if not exceptions.empty:
        st.markdown("#### Exception Report")
        st.dataframe(exceptions, use_container_width=True)

    if not matrix.empty:
        fig = px.bar(
            matrix, x="Currency", y="Unhedged Exposure", color="Severity",
            title="Risk Matrix Overview",
            color_discrete_map={"Critical": "#EF4444", "Medium": "#F59E0B", "Low": "#10B981"},
        )
        fig.update_layout(**plotly_config())
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown("#### Export Reports")
    ec1, ec2 = st.columns(2)
    with ec1:
        excel_bytes = generator.to_excel_bytes()
        st.download_button(
            "Download Excel Report",
            excel_bytes,
            file_name=f"fx_shield_audit_{summary['generated_at'][:10]}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    with ec2:
        pdf_bytes = generator.to_pdf_bytes()
        st.download_button(
            "Download PDF Report",
            pdf_bytes,
            file_name=f"fx_shield_audit_{summary['generated_at'][:10]}.pdf",
            mime="application/pdf",
        )
