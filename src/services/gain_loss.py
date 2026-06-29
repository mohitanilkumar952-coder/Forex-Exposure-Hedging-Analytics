"""FX Gain/Loss recalculation engine."""

import pandas as pd
import numpy as np


class GainLossEngine:
    """Recomputes historical FX gains and losses."""

    def __init__(self, exposure: pd.DataFrame, closing_rates: dict = None):
        self.exposure = exposure
        self.closing_rates = closing_rates or {}

    def compute(self) -> pd.DataFrame:
        """Compute gain/loss for each transaction."""
        if self.exposure.empty:
            return pd.DataFrame()

        rows = []
        for _, row in self.exposure.iterrows():
            currency = row["Currency"]
            closing = self.closing_rates.get(currency, row["Rate"] * (1 + np.random.uniform(-0.03, 0.03)))
            historical = row["Rate"]
            amount = row["Amount"]
            unrealized = amount * (closing - historical)
            realized = amount * (historical - row["Rate"]) if row["Date"] < pd.Timestamp.now() else 0

            rows.append({
                "Transaction ID": row["Transaction ID"],
                "Entity": row["Entity"],
                "Currency": currency,
                "Amount": amount,
                "Historical Rate": historical,
                "Closing Rate": round(closing, 6),
                "Unrealized G/L": round(unrealized, 2),
                "Realized G/L": round(realized, 2),
                "Total G/L": round(unrealized + realized, 2),
                "Date": row["Date"],
            })

        return pd.DataFrame(rows)

    def variance_summary(self, results: pd.DataFrame) -> pd.DataFrame:
        """Summarize variance by currency."""
        if results.empty:
            return pd.DataFrame()
        return results.groupby("Currency").agg({
            "Unrealized G/L": "sum",
            "Realized G/L": "sum",
            "Total G/L": "sum",
        }).reset_index()

    def timeline(self, results: pd.DataFrame) -> pd.DataFrame:
        """Gain/loss timeline by month."""
        if results.empty:
            return pd.DataFrame()
        df = results.copy()
        df["Month"] = df["Date"].dt.to_period("M").astype(str)
        return df.groupby("Month")["Total G/L"].sum().reset_index()
