"""Excel import center page."""

import streamlit as st
from st_aggrid import AgGrid, GridOptionsBuilder

from src.config import TEMPLATES_DIR
from src.data_loader import DataLoader, SessionDataStore


def render():
    st.markdown("### Excel Import Center")
    st.caption("Upload exposure and hedge contract data with automatic validation.")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Exposure Data")
        st.markdown("Required columns: Transaction ID, Entity, Currency, Amount, Rate, Date, Policy Limit")
        exp_file = st.file_uploader("Drop exposure file here", type=["xlsx", "xls"], key="exp_upload")

        template_path = TEMPLATES_DIR / "exposure_template.xlsx"
        if template_path.exists():
            with open(template_path, "rb") as f:
                st.download_button("Download Template", f, file_name="exposure_template.xlsx")

        if exp_file:
            result = DataLoader.validate_exposure(exp_file)
            if result.valid:
                st.success(f"Validated {len(result.dataframe)} exposure records")
                st.session_state.exposure_data = result.dataframe
                st.session_state.data_loaded = True
            else:
                st.error("Validation failed")
                for err in result.errors:
                    st.error(err)
            for warn in result.warnings:
                st.warning(warn)
            if result.dataframe is not None and not result.dataframe.empty:
                st.dataframe(result.dataframe.head(10), use_container_width=True)
            if result.errors or result.warnings:
                report = result.error_report()
                st.download_button(
                    "Download Error Report",
                    DataLoader.to_excel_bytes(report, "Errors"),
                    file_name="exposure_errors.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )

    with col2:
        st.markdown("#### Hedge Contract Data")
        st.markdown("Required columns: Contract ID, Currency, Contract Type, Forward Rate, Notional, Start Date, End Date")
        hed_file = st.file_uploader("Drop hedge file here", type=["xlsx", "xls"], key="hed_upload")

        template_path = TEMPLATES_DIR / "hedge_template.xlsx"
        if template_path.exists():
            with open(template_path, "rb") as f:
                st.download_button("Download Template", f, file_name="hedge_template.xlsx")

        if hed_file:
            result = DataLoader.validate_hedge(hed_file)
            if result.valid:
                st.success(f"Validated {len(result.dataframe)} hedge contracts")
                st.session_state.hedge_data = result.dataframe
                st.session_state.data_loaded = True
            else:
                st.error("Validation failed")
                for err in result.errors:
                    st.error(err)
            for warn in result.warnings:
                st.warning(warn)
            if result.dataframe is not None and not result.dataframe.empty:
                st.dataframe(result.dataframe.head(10), use_container_width=True)
            if result.errors or result.warnings:
                report = result.error_report()
                st.download_button(
                    "Download Error Report",
                    DataLoader.to_excel_bytes(report, "Errors"),
                    file_name="hedge_errors.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )

    st.markdown("---")
    st.markdown("#### Quick Start")
    qc1, qc2, qc3 = st.columns(3)
    with qc1:
        if st.button("Load Sample Exposure"):
            st.session_state.exposure_data = SessionDataStore.generate_sample_exposure()
            st.session_state.data_loaded = True
            st.success("Sample exposure loaded")
    with qc2:
        if st.button("Load Sample Hedge"):
            st.session_state.hedge_data = SessionDataStore.generate_sample_hedge()
            st.session_state.data_loaded = True
            st.success("Sample hedge loaded")
    with qc3:
        if st.button("Load All Sample Data"):
            st.session_state.exposure_data = SessionDataStore.generate_sample_exposure()
            st.session_state.hedge_data = SessionDataStore.generate_sample_hedge()
            st.session_state.data_loaded = True
            st.success("All sample data loaded")
            st.rerun()

    exp = SessionDataStore.get_exposure()
    hed = SessionDataStore.get_hedge()
    if not exp.empty or not hed.empty:
        st.markdown("#### Data Preview")
        tab1, tab2 = st.tabs(["Exposure", "Hedge Contracts"])
        with tab1:
            if not exp.empty:
                gb = GridOptionsBuilder.from_dataframe(exp)
                gb.configure_pagination(enabled=True, paginationPageSize=10)
                gb.configure_default_column(filterable=True, sortable=True)
                AgGrid(exp, gridOptions=gb.build(), height=300, theme="balham")
            else:
                st.info("No exposure data loaded")
        with tab2:
            if not hed.empty:
                gb = GridOptionsBuilder.from_dataframe(hed)
                gb.configure_pagination(enabled=True, paginationPageSize=10)
                gb.configure_default_column(filterable=True, sortable=True)
                AgGrid(hed, gridOptions=gb.build(), height=300, theme="balham")
            else:
                st.info("No hedge data loaded")
