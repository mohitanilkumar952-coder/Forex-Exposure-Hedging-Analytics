"""Dashboard page."""

import streamlit as st

from src.components.charts import (
    currency_heatmap,
    exposure_by_currency_chart,
    exposure_waterfall_chart,
    hedge_coverage_gauge,
    monthly_fx_trend_chart,
    mtm_trend_chart,
)
from src.components.kpi_cards import render_kpi_cards
from src.services.analytics import AnalyticsEngine
from src.session import get_filtered_exposure, get_filtered_hedge


def render() -> None:
    st.markdown("## 📊 Executive Dashboard")

    exposure = get_filtered_exposure()
    hedge = get_filtered_hedge()

    if exposure.empty:
        st.warning("No exposure data loaded. Go to **Import Data** or load sample data.")
        if st.button("Load Sample Data"):
            _load_samples()
            st.rerun()
        return

    engine = AnalyticsEngine(exposure, hedge)
    kpis = engine.compute_kpis()
    render_kpi_cards(kpis)

    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        currency_heatmap(engine.currency_heatmap_data())
    with col2:
        exposure_by_currency_chart(engine.exposure_by_currency())
    st.markdown("</div>", unsafe_allow_html=True)

    col3, col4 = st.columns(2)
    with col3:
        hedge_coverage_gauge(kpis.hedge_ratio)
    with col4:
        monthly_fx_trend_chart(engine.monthly_fx_trend())

    col5, col6 = st.columns(2)
    with col5:
        exposure_waterfall_chart(engine.exposure_waterfall())
    with col6:
        mtm_trend_chart(engine.mtm_trend())


def _load_samples() -> None:
    from pathlib import Path
    import pandas as pd
    data_dir = Path(__file__).resolve().parent.parent.parent / "data"
    exp_path = data_dir / "sample_exposure.xlsx"
    hed_path = data_dir / "sample_hedge_contracts.xlsx"
    if exp_path.exists():
        st.session_state["exposure_data"] = pd.read_excel(exp_path)
        st.session_state["exposure_data"]["Date"] = pd.to_datetime(st.session_state["exposure_data"]["Date"])
    if hed_path.exists():
        st.session_state["hedge_data"] = pd.read_excel(hed_path)
        st.session_state["hedge_data"]["Start Date"] = pd.to_datetime(st.session_state["hedge_data"]["Start Date"])
        st.session_state["hedge_data"]["End Date"] = pd.to_datetime(st.session_state["hedge_data"]["End Date"])
