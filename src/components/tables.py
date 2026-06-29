"""Table display components."""

import streamlit as st
from st_aggrid import AgGrid, GridOptionsBuilder


def render_interactive_table(df, key: str = "table"):
    """Render an interactive AgGrid table."""
    if df is None or df.empty:
        st.info("No data to display.")
        return

    gb = GridOptionsBuilder.from_dataframe(df)
    gb.configure_default_column(filterable=True, sortable=True, resizable=True)
    gb.configure_pagination(paginationAutoPageSize=True)
    gb.configure_grid_options(domLayout="normal")

    AgGrid(
        df,
        gridOptions=gb.build(),
        theme="streamlit",
        height=400,
        key=key,
        allow_unsafe_jscode=True,
    )


def render_styled_dataframe(df):
    """Render a styled Streamlit dataframe as fallback."""
    if df is None or df.empty:
        st.info("No data to display.")
        return
    st.dataframe(df, use_container_width=True, hide_index=True)
