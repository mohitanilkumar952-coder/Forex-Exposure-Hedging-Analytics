"""Reusable UI components for FX Shield."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from src.config import ASSETS_DIR, BRAND
from src.data_loader import SessionDataStore
from src.theme import plotly_layout_defaults


def logo_path() -> Path:
    for name in ("logo.png", "logo.jpg", "logo.jpeg", "logo.svg"):
        p = ASSETS_DIR / name
        if p.exists():
            return p
    return ASSETS_DIR / "logo.svg"


def render_header():
    """Top-left branded header."""
    lp = logo_path()
    col1, col2 = st.columns([1, 5])
    with col1:
        if lp.suffix.lower() == ".svg":
            st.image(str(lp), width=64)
        else:
            st.image(str(lp), width=64)
    with col2:
        st.markdown(
            """
            <div class="fx-header">
                <div>
                    <p class="fx-header-title">FX Shield</p>
                    <p class="fx-header-subtitle">Forex Exposure & Hedging Analytics</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_sidebar_branding():
    """Sidebar logo and brand mark."""
    lp = logo_path()
    col1, col2, col3 = st.sidebar.columns([1, 2, 1])
    with col2:
        st.image(str(lp), width=80)
    st.sidebar.markdown(
        '<p style="text-align:center;font-family:Georgia,serif;font-style:italic;'
        'color:#87CEEB;font-size:1.1rem;margin-top:0;">CAP AI</p>',
        unsafe_allow_html=True,
    )


def render_welcome():
    """Modern welcome screen."""
    st.markdown(
        """
        <div class="fx-welcome">
            <h1>Welcome to FX Shield</h1>
            <p style="color: #94A3B8; font-size: 1.1rem; max-width: 600px; margin: 1rem auto;">
                Enterprise-grade forex exposure management, hedge verification, and treasury analytics
                powered by CAP AI.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: str, delta: str = "", delta_color: str = "normal"):
    """Glassmorphism KPI card."""
    delta_html = f'<div class="fx-kpi-delta" style="color: {BRAND["success"] if delta_color == "normal" else BRAND["danger"]};">{delta}</div>' if delta else ""
    st.markdown(
        f"""
        <div class="fx-kpi-card">
            <div class="fx-kpi-label">{label}</div>
            <div class="fx-kpi-value">{value}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_row(metrics: list[tuple[str, str, str]]):
    """Render a row of KPI cards."""
    cols = st.columns(len(metrics))
    for col, (label, value, delta) in zip(cols, metrics):
        with col:
            kpi_card(label, value, delta)


def render_filters() -> tuple[list[str] | None, tuple | None]:
    """Sidebar date and currency filters."""
    st.sidebar.markdown("---")
    st.sidebar.markdown("##### Filters")

    currencies = SessionDataStore.available_currencies()
    selected_ccy = st.sidebar.multiselect(
        "Currency",
        options=currencies,
        default=currencies,
        key="currency_filter",
    ) if currencies else []

    exp = SessionDataStore.get_exposure()
    date_range = None
    if not exp.empty and "Date" in exp.columns:
        min_d = exp["Date"].min().date()
        max_d = exp["Date"].max().date()
        date_range = st.sidebar.date_input(
            "Date Range",
            value=(min_d, max_d),
            min_value=min_d,
            max_value=max_d,
            key="date_filter",
        )

    return (selected_ccy or None, date_range)


def get_filtered_data() -> tuple:
    """Return filtered exposure and hedge DataFrames."""
    currencies, date_range = None, None
    if "currency_filter" in st.session_state:
        currencies = st.session_state.currency_filter or None
    if "date_filter" in st.session_state:
        date_range = st.session_state.date_filter

    exp = SessionDataStore.filter_exposure(
        SessionDataStore.get_exposure(), currencies, date_range
    )
    hed = SessionDataStore.filter_hedge(SessionDataStore.get_hedge(), currencies)
    return exp, hed


def plotly_config():
    theme = st.session_state.get("theme", "dark")
    return plotly_layout_defaults(theme)


def glass_panel(title: str):
    """Context manager wrapper using markdown panel."""
    st.markdown(f'<div class="fx-glass-panel"><h4 style="margin-top:0;">{title}</h4>', unsafe_allow_html=True)


def status_badge(status: str) -> str:
    mapping = {
        "Green": "fx-badge-green",
        "Amber": "fx-badge-amber",
        "Red": "fx-badge-red",
        "Effective": "fx-badge-green",
        "Review": "fx-badge-amber",
        "Failed": "fx-badge-red",
    }
    css = mapping.get(status, "fx-badge-green")
    return f'<span class="fx-badge {css}">{status}</span>'
