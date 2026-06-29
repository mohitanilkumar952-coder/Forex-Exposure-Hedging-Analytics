"""Speculative exposure and policy violation detection."""

from __future__ import annotations

import pandas as pd

from src.analytics.exposure import ExposureAnalyzer


class RiskDetector:
    """Rules engine for FX risk alerts."""

    SEVERITY_ORDER = {"Critical": 0, "Medium": 1, "Low": 2}

    def __init__(self, exposure: pd.DataFrame, hedge: pd.DataFrame):
        self.exposure = exposure.copy() if not exposure.empty else pd.DataFrame()
        self.hedge = hedge.copy() if not hedge.empty else pd.DataFrame()
        self._analyzer = ExposureAnalyzer(exposure, hedge)

    def detect(self) -> pd.DataFrame:
        alerts: list[dict] = []

        if self.exposure.empty:
            return pd.DataFrame(columns=["Severity", "Rule", "Currency", "Detail"])

        hedge_ccys = set(self.hedge["Currency"].unique()) if not self.hedge.empty else set()
        exp_by_ccy = self.exposure.groupby("Currency")["Amount"].sum()
        hedge_by_ccy = self.hedge.groupby("Currency")["Notional"].sum() if not self.hedge.empty else pd.Series(dtype=float)

        for ccy, amount in exp_by_ccy.items():
            if ccy not in hedge_ccys:
                alerts.append(
                    {
                        "Severity": "Critical",
                        "Rule": "Exposure without underlying hedge",
                        "Currency": ccy,
                        "Detail": f"Unhedged exposure of {amount:,.0f} {ccy}",
                    }
                )

        for ccy in set(exp_by_ccy.index) | set(hedge_by_ccy.index):
            exp_amt = exp_by_ccy.get(ccy, 0)
            hed_amt = hedge_by_ccy.get(ccy, 0)
            if exp_amt == 0 and hed_amt > 0:
                alerts.append(
                    {
                        "Severity": "Critical",
                        "Rule": "Over-hedging",
                        "Currency": ccy,
                        "Detail": f"Hedge notional {hed_amt:,.0f} with no exposure",
                    }
                )
            elif hed_amt > exp_amt * 1.15:
                alerts.append(
                    {
                        "Severity": "Medium",
                        "Rule": "Over-hedging",
                        "Currency": ccy,
                        "Detail": f"Hedge exceeds exposure by {((hed_amt/exp_amt)-1)*100:.1f}%",
                    }
                )
            elif hed_amt < exp_amt * 0.60 and exp_amt > 0:
                alerts.append(
                    {
                        "Severity": "Medium",
                        "Rule": "Under-hedging",
                        "Currency": ccy,
                        "Detail": f"Coverage at {(hed_amt/exp_amt)*100:.1f}%",
                    }
                )

        breaches = self.exposure[self.exposure["Amount"] > self.exposure["Policy Limit"]]
        for _, row in breaches.iterrows():
            alerts.append(
                {
                    "Severity": "Critical",
                    "Rule": "Policy violation",
                    "Currency": row["Currency"],
                    "Detail": f"{row['Transaction ID']} exceeds limit by {row['Amount'] - row['Policy Limit']:,.0f}",
                }
            )

        if not self.hedge.empty:
            for _, contract in self.hedge.iterrows():
                ccy_exp = self.exposure[self.exposure["Currency"] == contract["Currency"]]
                if ccy_exp.empty:
                    alerts.append(
                        {
                            "Severity": "Low",
                            "Rule": "Contract mismatch",
                            "Currency": contract["Currency"],
                            "Detail": f"{contract['Contract ID']} has no matching exposure",
                        }
                    )

        df = pd.DataFrame(alerts)
        if df.empty:
            return df
        df["_order"] = df["Severity"].map(self.SEVERITY_ORDER)
        return df.sort_values("_order").drop(columns=["_order"]).reset_index(drop=True)

    def risk_matrix(self) -> pd.DataFrame:
        detail = self._analyzer.detail_table()
        if detail.empty:
            return pd.DataFrame()
        detail["Severity"] = detail["Risk Level"].map(
            {"🟢 Low": "Low", "🟡 Medium": "Medium", "🔴 Critical": "Critical"}
        )
        return detail[["Currency", "Unhedged Exposure", "Coverage %", "Severity"]]
