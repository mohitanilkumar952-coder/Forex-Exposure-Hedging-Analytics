"""Chart components using Plotly and Altair."""

import altair as alt
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import streamlit as st

from src.theme import COLORS


def _plotly_layout(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=COLORS["text_primary"], family="Inter"),
        margin=dict(l=40, r=20, t=40, b=40),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(gridcolor="rgba(135,206,235,0.1)", zerolinecolor="rgba(135,206,235,0.1)")
    fig.update_yaxes(gridcolor="rgba(135,206,235,0.1)", zerolinecolor="rgba(135,206,235,0.1)")
    return fig


def exposure_by_currency_chart(df: pd.DataFrame):
    if df.empty:
        st.info("No exposure data available.")
        return
    fig = px.bar(
        df, x="Currency", y=["Exposure", "Hedged", "Unhedged"],
        barmode="group",
        color_discrete_sequence=[COLORS["accent"], COLORS["success"], COLORS["warning"]],
        title="Exposure by Currency",
    )
    st.plotly_chart(_plotly_layout(fig), use_container_width=True)


def hedge_coverage_gauge(ratio: float):
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=ratio,
        title={"text": "Hedge Coverage %", "font": {"color": COLORS["text_primary"]}},
        delta={"reference": 80, "increasing": {"color": COLORS["success"]}, "decreasing": {"color": COLORS["danger"]}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": COLORS["text_muted"]},
            "bar": {"color": COLORS["accent"]},
            "bgcolor": "rgba(0,0,0,0)",
            "steps": [
                {"range": [0, 50], "color": "rgba(239,68,68,0.3)"},
                {"range": [50, 80], "color": "rgba(245,158,11,0.3)"},
                {"range": [80, 100], "color": "rgba(34,197,94,0.3)"},
            ],
            "threshold": {"line": {"color": COLORS["sky_blue"], "width": 2}, "value": 80},
        },
    ))
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font=dict(color=COLORS["text_primary"]))
    st.plotly_chart(fig, use_container_width=True)


def monthly_fx_trend_chart(df: pd.DataFrame):
    if df.empty:
        st.info("No trend data available.")
        return
    fig = px.area(df, x="Month", y="Exposure", title="Monthly FX Trend",
                  color_discrete_sequence=[COLORS["accent"]])
    fig.update_traces(fillcolor="rgba(77,166,255,0.2)")
    st.plotly_chart(_plotly_layout(fig), use_container_width=True)


def exposure_waterfall_chart(df: pd.DataFrame):
    if df.empty:
        st.info("No waterfall data available.")
        return
    fig = go.Figure(go.Waterfall(
        x=df["Category"], y=df["Amount"],
        connector={"line": {"color": COLORS["text_muted"]}},
        increasing={"marker": {"color": COLORS["success"]}},
        decreasing={"marker": {"color": COLORS["danger"]}},
    ))
    fig.update_layout(title="Exposure Waterfall")
    st.plotly_chart(_plotly_layout(fig), use_container_width=True)


def mtm_trend_chart(df: pd.DataFrame):
    if df.empty:
        st.info("No MTM data available.")
        return
    fig = px.line(df, x="Month", y="MTM", title="MTM Trend", markers=True,
                  color_discrete_sequence=[COLORS["sky_blue"]])
    st.plotly_chart(_plotly_layout(fig), use_container_width=True)


def currency_heatmap(df: pd.DataFrame):
    if df.empty:
        st.info("No heatmap data available.")
        return
    numeric_cols = [c for c in df.columns if c != "Currency"]
    if not numeric_cols:
        return
    melted = df.melt(id_vars="Currency", var_name="Month", value_name="Exposure")
    chart = alt.Chart(melted).mark_rect().encode(
        x=alt.X("Month:N", title="Month"),
        y=alt.Y("Currency:N", title="Currency"),
        color=alt.Color("Exposure:Q", scale=alt.Scale(scheme="blues"), title="Exposure"),
        tooltip=["Currency", "Month", "Exposure"],
    ).properties(title="Currency Exposure Heatmap", height=300).configure_view(strokeWidth=0)
    st.altair_chart(chart, use_container_width=True)


def gain_loss_timeline(df: pd.DataFrame):
    if df.empty:
        st.info("No gain/loss data available.")
        return
    fig = px.bar(df, x="Month", y="Total G/L", title="Gain/Loss Timeline",
                 color="Total G/L", color_continuous_scale=["#ef4444", "#22c55e"])
    st.plotly_chart(_plotly_layout(fig), use_container_width=True)


def variance_chart(df: pd.DataFrame):
    if df.empty:
        st.info("No variance data available.")
        return
    fig = px.bar(df, x="Currency", y=["Unrealized G/L", "Realized G/L"],
                 barmode="group", title="Variance by Currency",
                 color_discrete_sequence=[COLORS["accent"], COLORS["warning"]])
    st.plotly_chart(_plotly_layout(fig), use_container_width=True)


def effectiveness_gauge(value: float):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={"text": "Hedge Effectiveness %"},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": COLORS["success"] if value >= 80 else COLORS["warning"]},
            "steps": [
                {"range": [0, 60], "color": "rgba(239,68,68,0.3)"},
                {"range": [60, 80], "color": "rgba(245,158,11,0.3)"},
                {"range": [80, 100], "color": "rgba(34,197,94,0.3)"},
            ],
        },
    ))
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font=dict(color=COLORS["text_primary"]))
    st.plotly_chart(fig, use_container_width=True)
