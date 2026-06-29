"""Mark-to-Market and hedge effectiveness calculations."""

import pandas as pd
import numpy as np

from src.config import HEDGE_EFFECTIVENESS


class MTMEngine:
    """MTM accounting and hedge effectiveness analysis."""

    def __init__(self, exposure: pd.DataFrame, hedge: pd.DataFrame):
        self.exposure = exposure
        self.hedge = hedge

    def compute(self) -> pd.DataFrame:
        """Calculate MTM and effectiveness per currency."""
        if self.exposure.empty:
            return pd.DataFrame()

        rows = []
        for currency in self.exposure["Currency"].unique():
            exp = self.exposure[self.exposure["Currency"] == currency]
            hed = self.hedge[self.hedge["Currency"] == currency] if not self.hedge.empty else pd.DataFrame()

            total_exp = exp["Amount"].abs().sum()
            total_hedge = hed["Notional"].sum() if not hed.empty else 0
            effectiveness = min(total_hedge / total_exp, 1.0) if total_exp > 0 else 0

            latest_rate = exp.sort_values("Date").iloc[-1]["Rate"]
            hedge_rate = hed["Forward Rate"].mean() if not hed.empty else latest_rate
            mtm = total_exp * (latest_rate - hedge_rate)
            adjustment = mtm * (1 - effectiveness)

            traffic = self._traffic_light(effectiveness)

            rows.append({
                "Currency": currency,
                "Mark-to-Market": round(mtm, 2),
                "Effectiveness Ratio": round(effectiveness * 100, 1),
                "Accounting Adjustment": round(adjustment, 2),
                "Traffic Light": traffic,
            })

        return pd.DataFrame(rows)

    @staticmethod
    def _traffic_light(ratio: float) -> str:
        if ratio >= HEDGE_EFFECTIVENESS["effective"]:
            return "🟢 Effective"
        if ratio >= HEDGE_EFFECTIVENESS["review"]:
            return "🟡 Review"
        return "🔴 Failed"

    def effectiveness_gauge_value(self, results: pd.DataFrame) -> float:
        """Overall effectiveness ratio."""
        if results.empty:
            return 0.0
        return results["Effectiveness Ratio"].mean()
