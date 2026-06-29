"""Excel Import Center page."""

import io
from pathlib import Path

import pandas as pd
import streamlit as st

from src.config import DATA_DIR, EXPOSURE_COLUMNS, HEDGE_COLUMNS
from src.services.import_validator import ImportValidator


def render() -> None:
    st.markdown("## 📂 Excel Import Center")

    tab1, tab2, tab3 = st.tabs(["Exposure Data", "Hedge Contracts", "Templates"])

    with tab1:
        _render_exposure_upload()
    with tab2:
        _render_hedge_upload()
    with tab3:
        _render_templates()


def _render_exposure_upload() -> None:
    st.markdown("Upload exposure transactions with required columns:")
    st.code(", ".join(EXPOSURE_COLUMNS))

    uploaded = st.file_uploader("Drag & Drop Exposure File", type=["xlsx", "xls"], key="exp_upload")

    if uploaded:
        try:
            df = pd.read_excel(uploaded)
            validator = ImportValidator()
            valid_df, error_df = validator.validate_exposure(df)

            if not valid_df.empty:
                st.success(f"✅ {len(valid_df)} records validated successfully")
                st.session_state["exposure_data"] = valid_df
                st.session_state["exposure_errors"] = error_df
                st.markdown("#### Data Preview")
                st.dataframe(valid_df.head(20), use_container_width=True, hide_index=True)

            if not error_df.empty:
                st.error(f"⚠️ {len(error_df)} validation error(s) detected")
                st.dataframe(error_df, use_container_width=True, hide_index=True)
                csv = error_df.to_csv(index=False)
                st.download_button("Download Error Report", csv, "exposure_errors.csv", "text/csv")
        except Exception as e:
            st.error(f"Failed to process file: {e}")

    if st.session_state.get("exposure_data") is not None:
        st.info(f"Currently loaded: {len(st.session_state['exposure_data'])} exposure records")


def _render_hedge_upload() -> None:
    st.markdown("Upload hedge contract data with required columns:")
    st.code(", ".join(HEDGE_COLUMNS))

    uploaded = st.file_uploader("Drag & Drop Hedge File", type=["xlsx", "xls"], key="hedge_upload")

    if uploaded:
        try:
            df = pd.read_excel(uploaded)
            validator = ImportValidator()
            valid_df, error_df = validator.validate_hedge(df)

            if not valid_df.empty:
                st.success(f"✅ {len(valid_df)} contracts validated successfully")
                st.session_state["hedge_data"] = valid_df
                st.session_state["hedge_errors"] = error_df
                st.markdown("#### Data Preview")
                st.dataframe(valid_df.head(20), use_container_width=True, hide_index=True)

            if not error_df.empty:
                st.error(f"⚠️ {len(error_df)} validation error(s) detected")
                st.dataframe(error_df, use_container_width=True, hide_index=True)
                csv = error_df.to_csv(index=False)
                st.download_button("Download Error Report", csv, "hedge_errors.csv", "text/csv")
        except Exception as e:
            st.error(f"Failed to process file: {e}")

    if st.session_state.get("hedge_data") is not None:
        st.info(f"Currently loaded: {len(st.session_state['hedge_data'])} hedge contracts")


def _render_templates() -> None:
    st.markdown("Download sample Excel templates to get started:")

    col1, col2 = st.columns(2)
    with col1:
        exp_path = DATA_DIR / "sample_exposure.xlsx"
        if exp_path.exists():
            st.download_button(
                "📥 Exposure Template",
                exp_path.read_bytes(),
                "sample_exposure.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )
    with col2:
        hed_path = DATA_DIR / "sample_hedge_contracts.xlsx"
        if hed_path.exists():
            st.download_button(
                "📥 Hedge Contract Template",
                hed_path.read_bytes(),
                "sample_hedge_contracts.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

    if st.button("Load Sample Data into App", type="primary", use_container_width=True):
        _load_samples()
        st.success("Sample data loaded successfully!")
        st.rerun()


def _load_samples() -> None:
    exp_path = DATA_DIR / "sample_exposure.xlsx"
    hed_path = DATA_DIR / "sample_hedge_contracts.xlsx"
    if exp_path.exists():
        df = pd.read_excel(exp_path)
        df["Date"] = pd.to_datetime(df["Date"])
        st.session_state["exposure_data"] = df
    if hed_path.exists():
        df = pd.read_excel(hed_path)
        df["Start Date"] = pd.to_datetime(df["Start Date"])
        df["End Date"] = pd.to_datetime(df["End Date"])
        st.session_state["hedge_data"] = df
