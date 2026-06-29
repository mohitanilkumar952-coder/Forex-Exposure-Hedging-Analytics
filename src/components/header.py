"""Application header component."""

import streamlit as st

from src.config import APP_SUBTITLE, APP_TITLE, COMPANY_NAME
from src.theme import get_logo_path


def render_header() -> None:
    """Render branded top header with logo."""
    logo = get_logo_path()
    st.markdown(
        f"""
        <div class="fx-header">
            <img src="data:image/svg+xml;base64,{_svg_to_base64(logo)}" alt="{COMPANY_NAME} Logo"/>
            <div>
                <p class="fx-header-title">{APP_TITLE}</p>
                <p class="fx-header-subtitle">{APP_SUBTITLE}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _svg_to_base64(path: str) -> str:
    import base64
    from pathlib import Path
    p = Path(path)
    if not p.exists():
        return ""
    return base64.b64encode(p.read_bytes()).decode()


def render_welcome() -> None:
    """Render welcome screen."""
    logo = get_logo_path()
    st.markdown(
        f"""
        <div class="welcome-hero">
            <img src="data:image/svg+xml;base64,{_svg_to_base64(logo)}" alt="Logo" style="width:120px;margin-bottom:1.5rem;border-radius:12px;"/>
            <h1>Welcome to {APP_TITLE}</h1>
            <p>Enterprise-grade forex exposure and hedging analytics for treasury professionals.
            Upload your data or explore with sample datasets to get started.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            '<div class="kpi-card"><div class="kpi-label">Module</div><div class="kpi-value" style="font-size:1.2rem;">📊 Dashboard</div><div class="kpi-delta">Executive KPIs & charts</div></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            '<div class="kpi-card"><div class="kpi-label">Module</div><div class="kpi-value" style="font-size:1.2rem;">🛡 Hedge Engine</div><div class="kpi-delta">Verification & effectiveness</div></div>',
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            '<div class="kpi-card"><div class="kpi-label">Module</div><div class="kpi-value" style="font-size:1.2rem;">📑 Reports</div><div class="kpi-delta">Audit-ready exports</div></div>',
            unsafe_allow_html=True,
        )

    if st.button("Get Started →", type="primary", use_container_width=True):
        st.session_state["show_welcome"] = False
        st.rerun()
