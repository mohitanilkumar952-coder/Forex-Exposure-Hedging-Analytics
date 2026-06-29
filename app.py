"""FX Shield – Forex Exposure & Hedging Analytics Platform."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st
from streamlit_option_menu import option_menu

from src.config import NAV_ITEMS
from src.data_loader import SessionDataStore
from src.theme import inject_theme
from src.ui.components import render_filters, render_header, render_sidebar_branding
from src.ui.pages import (
    dashboard,
    exposure_analysis,
    fx_gain_loss,
    hedge_verification,
    import_center,
    mtm_analysis,
    reports,
    risk_detection,
)

PAGES = {
    "Dashboard": dashboard,
    "Import Data": import_center,
    "Exposure Analysis": exposure_analysis,
    "Hedge Verification": hedge_verification,
    "FX Gain/Loss": fx_gain_loss,
    "MTM Analysis": mtm_analysis,
    "Risk Detection": risk_detection,
    "Reports": reports,
}


def init_session_state():
    defaults = {
        "exposure_data": pd.DataFrame(),
        "hedge_data": pd.DataFrame(),
        "theme": "dark",
        "data_loaded": False,
        "page": "Dashboard",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


@st.cache_data
def load_sample_data():
    return SessionDataStore.generate_sample_exposure(), SessionDataStore.generate_sample_hedge()


def main():
    st.set_page_config(
        page_title="FX Shield | CAP AI",
        page_icon="🛡",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    init_session_state()
    inject_theme(st.session_state.theme)

    with st.sidebar:
        render_sidebar_branding()

        icons = [item[1] for item in NAV_ITEMS]
        labels = [item[0] for item in NAV_ITEMS]

        selected = option_menu(
            menu_title="Navigation",
            options=labels,
            icons=[
                "house", "folder", "currency-exchange", "shield-check",
                "graph-up", "bar-chart", "exclamation-triangle", "file-text",
            ],
            menu_icon="cast",
            default_index=labels.index(st.session_state.get("page", "Dashboard")),
            styles={
                "container": {"padding": "0", "background-color": "transparent"},
                "icon": {"color": "#87CEEB", "font-size": "16px"},
                "nav-link": {
                    "font-size": "14px",
                    "text-align": "left",
                    "margin": "2px 0",
                    "border-radius": "8px",
                    "color": "#E8F4FD",
                },
                "nav-link-selected": {
                    "background": "linear-gradient(90deg, #1A47B8, #2E5BFF)",
                    "color": "white",
                },
            },
        )
        st.session_state.page = selected

        st.markdown("---")
        theme = st.selectbox("Theme", ["dark", "light"], index=0 if st.session_state.theme == "dark" else 1)
        if theme != st.session_state.theme:
            st.session_state.theme = theme
            st.rerun()

        render_filters()

        st.markdown("---")
        st.caption("CAP AI © 2026 | FX Shield v1.0")

    render_header()

    page_module = PAGES.get(selected, dashboard)
    try:
        page_module.render()
    except Exception as exc:
        st.error(f"An error occurred: {exc}")
        st.exception(exc)


if __name__ == "__main__":
    main()
