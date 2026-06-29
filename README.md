# FX Shield – Forex Exposure & Hedging Analytics Platform

Enterprise-grade Streamlit application for treasury teams and audit firms. Built by **CAP AI**.

![FX Shield](assets/logo.svg)

## Features

- **Executive Dashboard** — KPI cards, heatmaps, gauges, waterfall charts, MTM trends
- **Excel Import Center** — Drag-and-drop upload with validation and error reports
- **Exposure Analysis** — Unhedged exposure, coverage %, risk scoring with drill-down
- **Hedge Verification** — Contract matching, date overlap, notional sufficiency checks
- **FX Gain/Loss** — Historical restatement, unrealized/realized G/L with exports
- **MTM Analysis** — Mark-to-market, effectiveness ratio, traffic-light status
- **Risk Detection** — Rules engine with severity-classified alerts
- **Audit Reports** — Executive summary, exceptions, risk matrix — Excel & PDF export

## Quick Start

```bash
# Clone or navigate to project
cd fx-shield

# Create virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Generate sample Excel templates
python scripts/generate_samples.py

# Run the application
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

## Project Structure

```
fx-shield/
├── app.py                  # Main Streamlit entry point
├── requirements.txt
├── README.md
├── assets/
│   └── logo.svg            # CAP AI brand logo (replace with logo.png)
├── data/
│   ├── templates/          # Excel upload templates
│   ├── sample_exposure.xlsx
│   └── sample_hedge.xlsx
├── scripts/
│   └── generate_samples.py
└── src/
    ├── config.py           # Brand palette, schemas
    ├── theme.py            # Glassmorphism CSS
    ├── data_loader.py      # Import & validation
    ├── analytics/          # Business logic engines
    ├── reports/            # Audit report generator
    └── ui/
        ├── components.py   # Reusable UI widgets
        └── pages/          # Module pages
```

## Logo & Branding

Place your company logo at `assets/logo.png` (preferred) or keep the included `logo.svg`.

Brand palette (CAP AI):
- Primary: `#1A47B8` / `#2E5BFF`
- Secondary: `#87CEEB` / `#99D9EA`

## Data Templates

### Exposure Data
| Column | Type |
|--------|------|
| Transaction ID | Text |
| Entity | Text |
| Currency | Text (ISO) |
| Amount | Number |
| Rate | Number |
| Date | Date |
| Policy Limit | Number |

### Hedge Contract Data
| Column | Type |
|--------|------|
| Contract ID | Text |
| Currency | Text |
| Contract Type | Forward/Swap/Option/NDF |
| Forward Rate | Number |
| Notional | Number |
| Start Date | Date |
| End Date | Date |

## Usage Tips

1. Click **Load Sample Data** on the Dashboard for instant demo
2. Use sidebar **Currency** and **Date Range** filters across all modules
3. Export audit reports from the **Reports** module
4. Toggle **Theme** (dark/light) in the sidebar

## Tech Stack

- Streamlit, Plotly, Pandas, NumPy, OpenPyXL, Altair
- Streamlit Extras, AgGrid, Option Menu
- FPDF2 for PDF export

## License

Proprietary — CAP AI © 2026
