"""Sidebar navigation and filters."""

import streamlit as st
from streamlit_option_menu import option_menu

from src.config import CURRENCIES
from src.theme import get_logo_path


NAV_ITEMS = [
    "Dashboard",
    "Import Data",
    "Exposure Analysis",
    "Hedge Verification",
    "FX Gain/Loss",
    "MTM Analysis",
    "Risk Detection",
    "Reports",
]

NAV_ICONS = [
    "house-fill",
    "folder2-open",
    "currency-exchange",
    "shield-check",
    "graph-up-arrow",
    "bar-chart-fill",
    "exclamation-triangle-fill",
    "file-earmark-text-fill",
]


def render_sidebar() -> str:
    """Render sidebar with navigation, filters, and theme switcher."""
    with st.sidebar:
        _render_brand()

        selected = option_menu(
            menu_title="Navigation",
            options=NAV_ITEMS,
            icons=NAV_ICONS,
            menu_icon="bank2",
            default_index=NAV_ITEMS.index(st.session_state.get("current_page", "Dashboard")),
            styles={
                "container": {"padding": "0", "background-color": "transparent"},
                "icon": {"color": "#87CEEB", "font-size": "16px"},
                "nav-link": {
                    "font-size": "14px",
                    "text-align": "left",
                    "margin": "2px 0",
                    "border-radius": "8px",
                    "color": "#e8f4fc",
                },
                "nav-link-selected": {
                    "background-color": "rgba(135, 206, 235, 0.2)",
                    "color": "#87CEEB",
                    "font-weight": "600",
                },
            },
        )

        st.session_state["current_page"] = selected
        st.divider()

        st.markdown("##### ⚙️ Settings")
        theme = st.selectbox("Theme", ["dark", "light"], index=0 if st.session_state.get("theme") == "dark" else 1)
        st.session_state["theme"] = theme

        st.session_state["prepared_by"] = st.text_input("Prepared By", value=st.session_state.get("prepared_by", ""))

        st.divider()
        st.markdown("##### 📅 Filters")
        col1, col2 = st.columns(2)
        with col1:
            st.session_state["date_filter_start"] = st.date_input("From", value=None, key="date_from")
        with col2:
            st.session_state["date_filter_end"] = st.date_input("To", value=None, key="date_to")

        st.session_state["currency_filter"] = st.multiselect(
            "Currencies", CURRENCIES, default=st.session_state.get("currency_filter", CURRENCIES)
        )

        st.divider()
        _render_data_status()

    return selected


def _render_brand() -> None:
    import base64
    from pathlib import Path
    logo_path = Path(get_logo_path())
    b64 = base64.b64encode(logo_path.read_bytes()).decode() if logo_path.exists() else ""
    st.markdown(
        f"""
        <div class="sidebar-brand">
            <img src="data:image/svg+xml;base64,{b64}" alt="CAP AI"/>
            <span>Powered by CAP AI</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_data_status() -> None:
    exp = st.session_state.get("exposure_data")
    hed = st.session_state.get("hedge_data")
    exp_count = len(exp) if exp is not None and not exp.empty else 0
    hed_count = len(hed) if hed is not None and not hed.empty else 0
    st.markdown("##### 📊 Data Status")
    st.caption(f"Exposure records: **{exp_count}**")
    st.caption(f"Hedge contracts: **{hed_count}**")
