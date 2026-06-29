"""Mark-to-market and hedge effectiveness analysis."""

from __future__ import annotations

import pandas as pd

from src.analytics.exposure import ExposureAnalyzer


class MTMAnalyzer:
    """MTM accounting and hedge effectiveness calculations."""

    def __init__(self, exposure: pd.DataFrame, hedge: pd.DataFrame):
        self.exposure = exposure.copy() if not exposure.empty else pd.DataFrame()
        self.hedge = hedge.copy() if not hedge.empty else pd.DataFrame()
        self._exposure_analyzer = ExposureAnalyzer(exposure, hedge)

    def compute_mtm(self) -> pd.DataFrame:
        if self.exposure.empty:
            return pd.DataFrame()

        hedge_rates = (
            self.hedge.groupby("Currency")["Forward Rate"].mean()
            if not self.hedge.empty
            else pd.Series(dtype=float)
        )

        rows = []
        for _, row in self.exposure.iterrows():
            ccy = row["Currency"]
            spot = row["Rate"]
            fwd = hedge_rates.get(ccy, spot)
            mtm = row["Amount"] * (fwd - spot)
            rows.append(
                {
                    "Transaction ID": row["Transaction ID"],
                    "Currency": ccy,
                    "Spot Rate": spot,
                    "Forward Rate": round(fwd, 4),
                    "Notional": row["Amount"],
                    "MTM Value": round(mtm, 2),
                }
            )
        return pd.DataFrame(rows)

    def effectiveness(self) -> dict:
        summary = self._exposure_analyzer.compute_summary()
        ratio = summary["hedge_ratio"] / 100.0

        if ratio >= 0.80:
            status = "Green"
            label = "Effective"
        elif ratio >= 0.60:
            status = "Amber"
            label = "Review"
        else:
            status = "Red"
            label = "Failed"

        mtm_df = self.compute_mtm()
        total_mtm = mtm_df["MTM Value"].sum() if not mtm_df.empty else 0.0
        adjustment = total_mtm * (1 - ratio)

        return {
            "effectiveness_ratio": round(ratio * 100, 1),
            "status": status,
            "label": label,
            "total_mtm": total_mtm,
            "accounting_adjustment": round(adjustment, 2),
        }

    def variance_chart_data(self) -> pd.DataFrame:
        mtm = self.compute_mtm()
        if mtm.empty:
            return pd.DataFrame()
        return mtm.groupby("Currency").agg({"MTM Value": "sum", "Notional": "sum"}).reset_index()
