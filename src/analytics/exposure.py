"""Forex exposure analysis engine."""

from __future__ import annotations

import pandas as pd

from src.config import RISK_THRESHOLDS


class ExposureAnalyzer:
    """Calculates unhedged exposure, coverage, and risk scores."""

    def __init__(self, exposure: pd.DataFrame, hedge: pd.DataFrame):
        self.exposure = exposure.copy() if not exposure.empty else pd.DataFrame()
        self.hedge = hedge.copy() if not hedge.empty else pd.DataFrame()

    def _hedge_by_currency(self) -> pd.Series:
        if self.hedge.empty:
            return pd.Series(dtype=float)
        return self.hedge.groupby("Currency")["Notional"].sum()

    def _exposure_by_currency(self) -> pd.Series:
        if self.exposure.empty:
            return pd.Series(dtype=float)
        return self.exposure.groupby("Currency")["Amount"].sum()

    def compute_summary(self) -> dict:
        total_exp = self.exposure["Amount"].sum() if not self.exposure.empty else 0.0
        hedge_map = self._hedge_by_currency()
        exp_map = self._exposure_by_currency()
        hedged = 0.0
        for ccy, amt in exp_map.items():
            hedged += min(amt, hedge_map.get(ccy, 0.0))
        unhedged = max(total_exp - hedged, 0.0)
        hedge_ratio = (hedged / total_exp * 100) if total_exp else 0.0
        breaches = self._policy_breaches()
        return {
            "total_exposure": total_exp,
            "hedged_exposure": hedged,
            "unhedged_exposure": unhedged,
            "hedge_ratio": hedge_ratio,
            "breach_count": len(breaches),
            "breach_pct": (len(breaches) / len(self.exposure) * 100) if len(self.exposure) else 0.0,
        }

    def _policy_breaches(self) -> pd.DataFrame:
        if self.exposure.empty:
            return pd.DataFrame()
        breaches = self.exposure[self.exposure["Amount"] > self.exposure["Policy Limit"]]
        return breaches

    def _risk_score(self, unhedged: float, total: float) -> tuple[float, str]:
        if total <= 0:
            return 0.0, "🟢 Low"
        ratio = unhedged / total
        if ratio <= RISK_THRESHOLDS["low"]:
            return ratio, "🟢 Low"
        if ratio <= RISK_THRESHOLDS["medium"]:
            return ratio, "🟡 Medium"
        return ratio, "🔴 Critical"

    def detail_table(self) -> pd.DataFrame:
        if self.exposure.empty:
            return pd.DataFrame()

        hedge_map = self._hedge_by_currency()
        rows = []
        for ccy, group in self.exposure.groupby("Currency"):
            total = group["Amount"].sum()
            covered = min(total, hedge_map.get(ccy, 0.0))
            unhedged = max(total - covered, 0.0)
            coverage = (covered / total * 100) if total else 0.0
            score, level = self._risk_score(unhedged, total)
            rows.append(
                {
                    "Currency": ccy,
                    "Total Exposure": total,
                    "Covered Amount": covered,
                    "Unhedged Exposure": unhedged,
                    "Coverage %": round(coverage, 1),
                    "Risk Score": round(score, 3),
                    "Risk Level": level,
                    "Transactions": len(group),
                }
            )
        return pd.DataFrame(rows).sort_values("Unhedged Exposure", ascending=False)

    def entity_drilldown(self, currency: str) -> pd.DataFrame:
        if self.exposure.empty:
            return pd.DataFrame()
        subset = self.exposure[self.exposure["Currency"] == currency].copy()
        hedge_total = self.hedge[self.hedge["Currency"] == currency]["Notional"].sum() if not self.hedge.empty else 0
        exp_total = subset["Amount"].sum()
        coverage_ratio = min(hedge_total / exp_total, 1.0) if exp_total else 0
        subset["Covered"] = subset["Amount"] * coverage_ratio
        subset["Unhedged"] = subset["Amount"] - subset["Covered"]
        return subset

    def heatmap_data(self) -> pd.DataFrame:
        if self.exposure.empty:
            return pd.DataFrame()
        pivot = self.exposure.pivot_table(
            index="Entity", columns="Currency", values="Amount", aggfunc="sum", fill_value=0
        )
        return pivot

    def monthly_trend(self) -> pd.DataFrame:
        if self.exposure.empty:
            return pd.DataFrame()
        df = self.exposure.copy()
        df["Month"] = df["Date"].dt.to_period("M").astype(str)
        return df.groupby(["Month", "Currency"])["Amount"].sum().reset_index()
