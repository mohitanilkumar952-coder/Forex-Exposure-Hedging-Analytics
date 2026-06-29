"""KPI card components."""

import streamlit as st

from src.models import KPIBundle


def render_kpi_cards(kpis: KPIBundle) -> None:
    """Render a row of KPI cards."""
    cards = [
        ("Total FX Exposure", f"${kpis.total_exposure:,.0f}", ""),
        ("Hedged Exposure", f"${kpis.hedged_exposure:,.0f}", ""),
        ("Unhedged Exposure", f"${kpis.unhedged_exposure:,.0f}", ""),
        ("Hedge Ratio", f"{kpis.hedge_ratio:.1f}%", ""),
        ("MTM Gain/Loss", f"${kpis.mtm_gain_loss:,.0f}", "positive" if kpis.mtm_gain_loss >= 0 else "negative"),
        ("Policy Breaches", str(kpis.policy_breaches), "alert" if kpis.policy_breaches > 0 else ""),
    ]

    cols = st.columns(6)
    for col, (label, value, style) in zip(cols, cards):
        with col:
            color = "#22c55e" if style == "positive" else "#ef4444" if style in ("negative", "alert") else "#87CEEB"
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-label">{label}</div>
                    <div class="kpi-value" style="color:{color};">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
