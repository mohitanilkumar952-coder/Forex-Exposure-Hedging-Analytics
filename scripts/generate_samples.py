"""Generate sample Excel templates for FX Shield."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pandas as pd

from src.config import EXPOSURE_COLUMNS, HEDGE_COLUMNS, TEMPLATES_DIR
from src.data_loader import SessionDataStore


def main():
    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

    exposure = SessionDataStore.generate_sample_exposure(30)
    hedge = SessionDataStore.generate_sample_hedge(15)

    exposure[EXPOSURE_COLUMNS].to_excel(TEMPLATES_DIR / "exposure_template.xlsx", index=False)
    hedge[HEDGE_COLUMNS].to_excel(TEMPLATES_DIR / "hedge_template.xlsx", index=False)

    exposure.to_excel(TEMPLATES_DIR.parent / "sample_exposure.xlsx", index=False)
    hedge.to_excel(TEMPLATES_DIR.parent / "sample_hedge.xlsx", index=False)

    print("Sample files created in data/templates/")


if __name__ == "__main__":
    main()
