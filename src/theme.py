"""Glassmorphism theme and custom CSS injection."""

from src.config import BRAND


def inject_theme(theme: str = "dark") -> None:
    """Inject premium glassmorphism CSS into Streamlit."""
    import streamlit as st

    is_dark = theme == "dark"
    bg = BRAND["dark_bg"] if is_dark else "#E8F4FD"
    card_bg = "rgba(26, 71, 184, 0.18)" if is_dark else "rgba(255, 255, 255, 0.75)"
    text = BRAND["text_primary"] if is_dark else "#0A1628"
    muted = BRAND["text_muted"] if is_dark else "#475569"

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:ital,wght@1,700&display=swap');

        .stApp {{
            background: linear-gradient(135deg, {bg} 0%, #0D1B3E 50%, {bg} 100%);
            font-family: 'Inter', sans-serif;
            color: {text};
        }}

        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, rgba(10,22,40,0.95) 0%, rgba(26,71,184,0.25) 100%);
            backdrop-filter: blur(20px);
            border-right: 1px solid {BRAND["glass_border"]};
        }}

        [data-testid="stSidebar"] .stMarkdown {{
            color: {text};
        }}

        .fx-header {{
            display: flex;
            align-items: center;
            gap: 1.25rem;
            padding: 1rem 0 1.5rem 0;
            border-bottom: 1px solid {BRAND["glass_border"]};
            margin-bottom: 1.5rem;
            animation: fadeSlideDown 0.6s ease-out;
        }}

        .fx-header img {{
            height: 64px;
            width: 64px;
            border-radius: 12px;
            box-shadow: 0 8px 32px rgba(46, 91, 255, 0.35);
        }}

        .fx-header-title {{
            font-family: 'Playfair Display', serif;
            font-style: italic;
            font-size: 2rem;
            font-weight: 700;
            background: linear-gradient(90deg, {BRAND["secondary"]}, {BRAND["primary_light"]});
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 0;
            line-height: 1.1;
        }}

        .fx-header-subtitle {{
            color: {muted};
            font-size: 0.85rem;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            margin: 0.25rem 0 0 0;
        }}

        .fx-kpi-card {{
            background: {card_bg};
            backdrop-filter: blur(16px);
            border: 1px solid {BRAND["glass_border"]};
            border-radius: 16px;
            padding: 1.25rem 1.5rem;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            animation: fadeSlideUp 0.5s ease-out both;
            height: 100%;
        }}

        .fx-kpi-card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 12px 40px rgba(46, 91, 255, 0.25);
            border-color: {BRAND["primary_light"]};
        }}

        .fx-kpi-label {{
            color: {muted};
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: 0.5rem;
        }}

        .fx-kpi-value {{
            font-size: 1.75rem;
            font-weight: 700;
            color: {text};
            line-height: 1.2;
        }}

        .fx-kpi-delta {{
            font-size: 0.8rem;
            margin-top: 0.35rem;
        }}

        .fx-glass-panel {{
            background: {card_bg};
            backdrop-filter: blur(16px);
            border: 1px solid {BRAND["glass_border"]};
            border-radius: 16px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            animation: fadeSlideUp 0.6s ease-out both;
        }}

        .fx-welcome {{
            text-align: center;
            padding: 3rem 2rem;
            background: linear-gradient(135deg, rgba(26,71,184,0.3), rgba(135,206,235,0.1));
            border-radius: 24px;
            border: 1px solid {BRAND["glass_border"]};
            backdrop-filter: blur(20px);
            animation: fadeSlideUp 0.8s ease-out;
        }}

        .fx-welcome h1 {{
            font-family: 'Playfair Display', serif;
            font-style: italic;
            font-size: 2.5rem;
            background: linear-gradient(90deg, {BRAND["secondary"]}, #fff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}

        .fx-badge {{
            display: inline-block;
            padding: 0.25rem 0.75rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
        }}

        .fx-badge-green {{ background: rgba(16,185,129,0.2); color: {BRAND["success"]}; }}
        .fx-badge-amber {{ background: rgba(245,158,11,0.2); color: {BRAND["warning"]}; }}
        .fx-badge-red {{ background: rgba(239,68,68,0.2); color: {BRAND["danger"]}; }}

        .fx-sidebar-brand {{
            text-align: center;
            padding: 1rem 0 1.5rem;
            border-bottom: 1px solid {BRAND["glass_border"]};
            margin-bottom: 1rem;
        }}

        .fx-sidebar-brand img {{
            width: 80px;
            height: 80px;
            border-radius: 50%;
            box-shadow: 0 0 30px rgba(46, 91, 255, 0.4);
        }}

        .fx-sidebar-brand p {{
            font-family: 'Playfair Display', serif;
            font-style: italic;
            font-size: 1.1rem;
            color: {BRAND["secondary"]};
            margin: 0.75rem 0 0;
        }}

        div[data-testid="stMetric"] {{
            background: {card_bg};
            backdrop-filter: blur(12px);
            border: 1px solid {BRAND["glass_border"]};
            border-radius: 12px;
            padding: 1rem;
        }}

        .stButton > button {{
            background: linear-gradient(135deg, {BRAND["primary"]}, {BRAND["primary_light"]});
            color: white;
            border: none;
            border-radius: 10px;
            font-weight: 600;
            transition: all 0.3s ease;
        }}

        .stButton > button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 24px rgba(46, 91, 255, 0.4);
        }}

        @keyframes fadeSlideUp {{
            from {{ opacity: 0; transform: translateY(20px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        @keyframes fadeSlideDown {{
            from {{ opacity: 0; transform: translateY(-12px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        #MainMenu, footer, header {{ visibility: hidden; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def plotly_layout_defaults(theme: str = "dark") -> dict:
    """Return Plotly layout defaults matching brand theme."""
    text = BRAND["text_primary"] if theme == "dark" else "#0A1628"
    return {
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "font": {"family": "Inter, sans-serif", "color": text, "size": 12},
        "margin": {"l": 40, "r": 20, "t": 50, "b": 40},
        "colorway": [BRAND["primary_light"], BRAND["secondary"], BRAND["accent"], BRAND["success"], BRAND["warning"]],
    }
