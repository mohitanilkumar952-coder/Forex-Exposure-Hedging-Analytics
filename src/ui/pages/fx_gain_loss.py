"""FX gain/loss recalculation page."""

import plotly.express as px
import streamlit as st
from st_aggrid import AgGrid, GridOptionsBuilder

from src.analytics.fx_gain_loss import FXGainLossCalculator
from src.data_loader import DataLoader
from src.ui.components import get_filtered_data, plotly_config


def render():
    st.markdown("### Forex Gain / Loss Recalculation")
    exp, _ = get_filtered_data()

    if exp.empty:
        st.warning("No exposure data available.")
        return

    st.markdown("#### Closing Rates (optional override)")
    currencies = sorted(exp["Currency"].unique())
    closing_rates = {}
    cols = st.columns(min(len(currencies), 4))
    for i, ccy in enumerate(currencies):
        default = round(exp[exp["Currency"] == ccy]["Rate"].mean() * 1.02, 4)
        with cols[i % len(cols)]:
            closing_rates[ccy] = st.number_input(f"{ccy} Close", value=default, format="%.4f", key=f"close_{ccy}")

    calc = FXGainLossCalculator(exp, closing_rates)
    gl_df = calc.compute()

    total_unreal = gl_df["Unrealized G/L"].sum()
    total_real = gl_df["Realized G/L"].sum()
    total_gl = gl_df["Total G/L"].sum()

    c1, c2, c3 = st.columns(3)
    c1.metric("Unrealized G/L", f"${total_unreal:,.0f}")
    c2.metric("Realized G/L", f"${total_real:,.0f}")
    c3.metric("Total G/L", f"${total_gl:,.0f}")

    st.markdown("#### Gain/Loss Detail")
    gb = GridOptionsBuilder.from_dataframe(gl_df)
    gb.configure_pagination(enabled=True, paginationPageSize=15)
    AgGrid(gl_df, gridOptions=gb.build(), height=350, theme="balham")

    c4, c5 = st.columns(2)
    layout = plotly_config()
    with c4:
        variance = calc.variance_by_currency(gl_df)
        fig = px.bar(variance, x="Currency", y="Total G/L", title="Variance by Currency", color="Total G/L",
                     color_continuous_scale=["#EF4444", "#10B981"])
        fig.update_layout(**layout)
        st.plotly_chart(fig, use_container_width=True)

    with c5:
        timeline = calc.timeline(gl_df)
        if not timeline.empty:
            fig = px.line(timeline, x="Month", y="Total G/L", title="Gain/Loss Timeline", markers=True)
            fig.update_layout(**layout)
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Export")
    ec1, ec2 = st.columns(2)
    with ec1:
        st.download_button(
            "Export Excel",
            DataLoader.to_excel_bytes(gl_df, "FX Gain Loss"),
            file_name="fx_gain_loss.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    with ec2:
        from src.reports.audit_report import AuditReportGenerator
        _, hed = get_filtered_data()
        pdf = AuditReportGenerator(exp, hed).to_pdf_bytes()
        st.download_button("Export PDF Summary", pdf, file_name="fx_gl_summary.pdf", mime="application/pdf")
