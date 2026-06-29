"""Session state initialization and management."""

import streamlit as st
import pandas as pd

from src.config import CURRENCIES


def init_session_state() -> None:
    """Initialize all session state variables with defaults."""
    defaults = {
        "initialized": True,
        "theme": "dark",
        "show_welcome": True,
        "prepared_by": "Treasury Analytics Team",
        "date_filter_start": None,
        "date_filter_end": None,
        "currency_filter": CURRENCIES,
        "exposure_data": None,
        "hedge_data": None,
        "exposure_errors": None,
        "hedge_errors": None,
        "current_page": "Dashboard",
        "analysis_results": None,
        "verification_results": None,
        "gain_loss_results": None,
        "mtm_results": None,
        "risk_alerts": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_filtered_exposure() -> pd.DataFrame:
    """Return exposure data filtered by session date/currency filters."""
    df = st.session_state.get("exposure_data")
    if df is None or df.empty:
        return pd.DataFrame()
    result = df.copy()
    if st.session_state.get("currency_filter"):
        result = result[result["Currency"].isin(st.session_state["currency_filter"])]
    start = st.session_state.get("date_filter_start")
    end = st.session_state.get("date_filter_end")
    if start is not None:
        result = result[result["Date"] >= pd.Timestamp(start)]
    if end is not None:
        result = result[result["Date"] <= pd.Timestamp(end)]
    return result


def get_filtered_hedge() -> pd.DataFrame:
    """Return hedge data filtered by session currency filters."""
    df = st.session_state.get("hedge_data")
    if df is None or df.empty:
        return pd.DataFrame()
    result = df.copy()
    if st.session_state.get("currency_filter"):
        result = result[result["Currency"].isin(st.session_state["currency_filter"])]
    return result
