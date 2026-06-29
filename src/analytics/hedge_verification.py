"""Hedge verification engine."""

from __future__ import annotations

import pandas as pd


class HedgeVerifier:
    """Validates hedge contracts against underlying exposures."""

    def __init__(self, exposure: pd.DataFrame, hedge: pd.DataFrame):
        self.exposure = exposure.copy() if not exposure.empty else pd.DataFrame()
        self.hedge = hedge.copy() if not hedge.empty else pd.DataFrame()

    def verify(self) -> pd.DataFrame:
        if self.exposure.empty or self.hedge.empty:
            return pd.DataFrame(
                columns=["Contract", "Underlying", "Status", "Variance", "Comments"]
            )

        exp_by_ccy = self.exposure.groupby("Currency")["Amount"].sum()
        results = []

        for _, contract in self.hedge.iterrows():
            ccy = contract["Currency"]
            notional = contract["Notional"]
            underlying = exp_by_ccy.get(ccy, 0.0)
            variance = notional - underlying

            comments = []
            status = "✔ Valid"

            if underlying == 0:
                status = "✖ Invalid"
                comments.append("No underlying exposure for currency")
            elif abs(variance) / underlying > 0.15:
                if variance > 0:
                    status = "⚠ Partial Match"
                    comments.append("Over-hedged vs underlying")
                else:
                    status = "⚠ Partial Match"
                    comments.append("Under-hedged vs underlying")
            elif abs(variance) / underlying > 0.05:
                status = "⚠ Partial Match"
                comments.append("Minor notional variance")

            overlap = self._check_date_overlap(contract)
            if not overlap:
                comments.append("Contract dates do not overlap exposure period")

            if contract["Contract Type"] not in ("Forward", "Swap", "Option", "NDF"):
                comments.append("Unrecognized contract type")

            results.append(
                {
                    "Contract": contract["Contract ID"],
                    "Underlying": f"{ccy} ({underlying:,.0f})",
                    "Status": status,
                    "Variance": variance,
                    "Comments": "; ".join(comments) if comments else "All checks passed",
                }
            )

        return pd.DataFrame(results)

    def _check_date_overlap(self, contract: pd.Series) -> bool:
        if self.exposure.empty:
            return False
        ccy_exp = self.exposure[self.exposure["Currency"] == contract["Currency"]]
        if ccy_exp.empty:
            return False
        exp_min = ccy_exp["Date"].min()
        exp_max = ccy_exp["Date"].max()
        return contract["Start Date"] <= exp_max and contract["End Date"] >= exp_min

    def summary_counts(self, results: pd.DataFrame) -> dict:
        if results.empty:
            return {"valid": 0, "partial": 0, "invalid": 0}
        return {
            "valid": (results["Status"] == "✔ Valid").sum(),
            "partial": (results["Status"] == "⚠ Partial Match").sum(),
            "invalid": (results["Status"] == "✖ Invalid").sum(),
        }
