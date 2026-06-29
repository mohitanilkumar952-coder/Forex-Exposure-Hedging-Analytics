"""Executive dashboard page."""

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analytics.exposure import ExposureAnalyzer
from src.analytics.fx_gain_loss import FXGainLossCalculator
from src.analytics.mtm import MTMAnalyzer
from src.ui.components import get_filtered_data, plotly_config, render_kpi_row, render_welcome


def render():
    exp, hed = get_filtered_data()

    if exp.empty:
        render_welcome()
        st.info("Upload exposure and hedge data via **Import Data** or load sample data to begin.")
        if st.button("Load Sample Data"):
            from src.data_loader import SessionDataStore

            st.session_state.exposure_data = SessionDataStore.generate_sample_exposure()
            st.session_state.hedge_data = SessionDataStore.generate_sample_hedge()
            st.session_state.data_loaded = True
            st.rerun()
        return

    analyzer = ExposureAnalyzer(exp, hed)
    mtm = MTMAnalyzer(exp, hed)
    gl_calc = FXGainLossCalculator(exp)
    gl_df = gl_calc.compute()

    summary = analyzer.compute_summary()
    eff = mtm.effectiveness()
    mtm_total = gl_df["Total G/L"].sum() if not gl_df.empty else 0.0

    render_kpi_row([
        ("Total FX Exposure", f"${summary['total_exposure']:,.0f}", "Portfolio-wide"),
        ("Hedged Exposure", f"${summary['hedged_exposure']:,.0f}", f"{summary['hedge_ratio']:.1f}% ratio"),
        ("Unhedged Exposure", f"${summary['unhedged_exposure']:,.0f}", "Requires review"),
        ("Hedge Ratio", f"{summary['hedge_ratio']:.1f}%", eff["label"]),
        ("MTM Gain/Loss", f"${mtm_total:,.0f}", "Unrealized + Realized"),
        ("Policy Breaches", str(summary["breach_count"]), f"{summary['breach_pct']:.1f}% of txns"),
    ])

    st.markdown("<br>", unsafe_allow_html=True)
    layout = plotly_config()

    c1, c2 = st.columns(2)
    with c1:
        detail = analyzer.detail_table()
        if not detail.empty:
            fig = px.bar(
                detail, x="Currency", y="Total Exposure",
                color="Unhedged Exposure", title="Exposure by Currency",
                color_continuous_scale=["#1A47B8", "#EF4444"],
            )
            fig.update_layout(**layout)
            st.plotly_chart(fig, use_container_width=True)

    with c2:
        if not detail.empty:
            fig = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=summary["hedge_ratio"],
                title={"text": "Hedge Coverage"},
                delta={"reference": 80},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#2E5BFF"},
                    "steps": [
                        {"range": [0, 60], "color": "rgba(239,68,68,0.3)"},
                        {"range": [60, 80], "color": "rgba(245,158,11,0.3)"},
                        {"range": [80, 100], "color": "rgba(16,185,129,0.3)"},
                    ],
                },
            ))
            fig.update_layout(**layout, height=350)
            st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        heatmap = analyzer.heatmap_data()
        if not heatmap.empty:
            fig = px.imshow(
                heatmap.values,
                x=heatmap.columns.tolist(),
                y=heatmap.index.tolist(),
                title="Currency Exposure Heatmap",
                color_continuous_scale="Blues",
                aspect="auto",
            )
            fig.update_layout(**layout)
            st.plotly_chart(fig, use_container_width=True)

    with c4:
        trend = analyzer.monthly_trend()
        if not trend.empty:
            fig = px.line(trend, x="Month", y="Amount", color="Currency", title="Monthly FX Trend")
            fig.update_layout(**layout)
            st.plotly_chart(fig, use_container_width=True)

    c5, c6 = st.columns(2)
    with c5:
        if not detail.empty:
            fig = go.Figure(go.Waterfall(
                name="Exposure",
                orientation="v",
                x=detail["Currency"].tolist(),
                y=detail["Total Exposure"].tolist(),
                connector={"line": {"color": "#87CEEB"}},
            ))
            fig.update_layout(title="Exposure Waterfall", **layout)
            st.plotly_chart(fig, use_container_width=True)

    with c6:
        if not gl_df.empty:
            timeline = gl_calc.timeline(gl_df)
            if not timeline.empty:
                fig = px.area(timeline, x="Month", y="Total G/L", title="MTM / G-L Trend")
                fig.update_layout(**layout)
                st.plotly_chart(fig, use_container_width=True)
