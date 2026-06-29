"""Application configuration and schema definitions."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"
DATA_DIR = ROOT_DIR / "data"
TEMPLATES_DIR = DATA_DIR / "templates"

# CAP AI brand palette
BRAND = {
    "primary": "#1A47B8",
    "primary_light": "#2E5BFF",
    "secondary": "#87CEEB",
    "secondary_light": "#99D9EA",
    "accent": "#4DA6FF",
    "success": "#10B981",
    "warning": "#F59E0B",
    "danger": "#EF4444",
    "dark_bg": "#0A1628",
    "dark_card": "rgba(26, 71, 184, 0.12)",
    "glass_border": "rgba(135, 206, 235, 0.25)",
    "text_primary": "#E8F4FD",
    "text_muted": "#94A3B8",
}

EXPOSURE_COLUMNS = [
    "Transaction ID",
    "Entity",
    "Currency",
    "Amount",
    "Rate",
    "Date",
    "Policy Limit",
]

HEDGE_COLUMNS = [
    "Contract ID",
    "Currency",
    "Contract Type",
    "Forward Rate",
    "Notional",
    "Start Date",
    "End Date",
]

RISK_THRESHOLDS = {
    "low": 0.25,
    "medium": 0.60,
}

NAV_ITEMS = [
    ("Dashboard", "🏠"),
    ("Import Data", "📂"),
    ("Exposure Analysis", "💱"),
    ("Hedge Verification", "🛡"),
    ("FX Gain/Loss", "📈"),
    ("MTM Analysis", "📊"),
    ("Risk Detection", "🚨"),
    ("Reports", "📑"),
]
