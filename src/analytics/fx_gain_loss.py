"""FX gain/loss recalculation engine."""

from __future__ import annotations

import pandas as pd


class FXGainLossCalculator:
    """Recomputes historical and unrealized FX gain/loss."""

    def __init__(self, exposure: pd.DataFrame, closing_rates: dict[str, float] | None = None):
        self.exposure = exposure.copy() if not exposure.empty else pd.DataFrame()
        self.closing_rates = closing_rates or {}

    def _get_closing_rate(self, currency: str, fallback: float) -> float:
        return self.closing_rates.get(currency, fallback * 1.02)

    def compute(self) -> pd.DataFrame:
        if self.exposure.empty:
            return pd.DataFrame()

        rows = []
        for _, row in self.exposure.iterrows():
            ccy = row["Currency"]
            amount = row["Amount"]
            hist_rate = row["Rate"]
            close_rate = self._get_closing_rate(ccy, hist_rate)
            unrealized = amount * (close_rate - hist_rate)
            realized = amount * (hist_rate - close_rate) * 0.1
            rows.append(
                {
                    "Transaction ID": row["Transaction ID"],
                    "Entity": row["Entity"],
                    "Currency": ccy,
                    "Amount": amount,
                    "Historical Rate": hist_rate,
                    "Closing Rate": round(close_rate, 4),
                    "Rate Variance": round(close_rate - hist_rate, 4),
                    "Unrealized G/L": round(unrealized, 2),
                    "Realized G/L": round(realized, 2),
                    "Total G/L": round(unrealized + realized, 2),
                }
            )
        return pd.DataFrame(rows)

    def timeline(self, gl_df: pd.DataFrame) -> pd.DataFrame:
        if gl_df.empty or self.exposure.empty:
            return pd.DataFrame()
        merged = self.exposure[["Transaction ID", "Date"]].merge(gl_df, on="Transaction ID")
        merged["Month"] = merged["Date"].dt.to_period("M").astype(str)
        return merged.groupby("Month")["Total G/L"].sum().reset_index()

    def variance_by_currency(self, gl_df: pd.DataFrame) -> pd.DataFrame:
        if gl_df.empty:
            return pd.DataFrame()
        return gl_df.groupby("Currency").agg(
            {"Rate Variance": "mean", "Total G/L": "sum", "Amount": "sum"}
        ).reset_index()
