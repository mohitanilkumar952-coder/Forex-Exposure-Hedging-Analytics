"""Core FX analytics engine."""

from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from src.config import RISK_THRESHOLDS
from src.models import KPIBundle, RiskLevel
from src.session import get_filtered_exposure, get_filtered_hedge


class AnalyticsEngine:
    """Central analytics engine for FX exposure calculations."""

    def __init__(self, exposure: Optional[pd.DataFrame] = None, hedge: Optional[pd.DataFrame] = None):
        self.exposure = exposure if exposure is not None else get_filtered_exposure()
        self.hedge = hedge if hedge is not None else get_filtered_hedge()

    def compute_kpis(self) -> KPIBundle:
        """Calculate executive summary KPIs."""
        if self.exposure.empty:
            return KPIBundle()

        total = self.exposure["Amount"].abs().sum()
        hedged = self._compute_hedged_amount()
        unhedged = max(total - hedged, 0)
        ratio = (hedged / total * 100) if total > 0 else 0
        mtm = self._compute_mtm()
        breaches = self._count_breaches()

        return KPIBundle(
            total_exposure=total,
            hedged_exposure=hedged,
            unhedged_exposure=unhedged,
            hedge_ratio=ratio,
            mtm_gain_loss=mtm,
            policy_breaches=breaches,
        )

    def _compute_hedged_amount(self) -> float:
        if self.hedge.empty:
            return 0.0
        return self.hedge["Notional"].sum()

    def _compute_mtm(self) -> float:
        if self.exposure.empty:
            return 0.0
        closing_rates = self._get_closing_rates()
        mtm = 0.0
        for _, row in self.exposure.iterrows():
            currency = row["Currency"]
            closing = closing_rates.get(currency, row["Rate"])
            mtm += row["Amount"] * (closing - row["Rate"])
        return mtm

    def _count_breaches(self) -> int:
        if self.exposure.empty:
            return 0
        breaches = 0
        for _, row in self.exposure.iterrows():
            limit = row.get("Policy Limit", 0)
            if limit > 0 and abs(row["Amount"]) > limit:
                breaches += 1
        return breaches

    def exposure_by_currency(self) -> pd.DataFrame:
        """Aggregate exposure by currency."""
        if self.exposure.empty:
            return pd.DataFrame(columns=["Currency", "Exposure", "Hedged", "Unhedged"])
        exp = self.exposure.groupby("Currency")["Amount"].apply(lambda x: x.abs().sum()).reset_index()
        exp.columns = ["Currency", "Exposure"]
        if not self.hedge.empty:
            hedged = self.hedge.groupby("Currency")["Notional"].sum().reset_index()
            hedged.columns = ["Currency", "Hedged"]
            result = exp.merge(hedged, on="Currency", how="left")
            result["Hedged"] = result["Hedged"].fillna(0)
        else:
            result = exp.copy()
            result["Hedged"] = 0
        result["Unhedged"] = (result["Exposure"] - result["Hedged"]).clip(lower=0)
        return result

    def exposure_analysis_table(self) -> pd.DataFrame:
        """Build detailed exposure analysis with risk scoring."""
        if self.exposure.empty:
            return pd.DataFrame()

        hedge_by_currency = (
            self.hedge.groupby("Currency")["Notional"].sum().to_dict() if not self.hedge.empty else {}
        )
        rows = []
        for currency in self.exposure["Currency"].unique():
            curr_exp = self.exposure[self.exposure["Currency"] == currency]
            total = curr_exp["Amount"].abs().sum()
            covered = min(hedge_by_currency.get(currency, 0), total)
            unhedged = total - covered
            coverage_pct = (covered / total * 100) if total > 0 else 0
            breach_pct = self._breach_pct(curr_exp)
            risk = self._score_risk(unhedged, total, breach_pct)

            rows.append({
                "Currency": currency,
                "Total Exposure": total,
                "Covered Amount": covered,
                "Unhedged Exposure": unhedged,
                "Coverage %": round(coverage_pct, 1),
                "Breach %": round(breach_pct, 1),
                "Risk Score": risk.value,
                "Risk Indicator": self._risk_emoji(risk),
            })

        return pd.DataFrame(rows)

    def _breach_pct(self, df: pd.DataFrame) -> float:
        if df.empty:
            return 0.0
        limits = df["Policy Limit"].replace(0, np.nan)
        if limits.isna().all():
            return 0.0
        breached = (df["Amount"].abs() > limits).sum()
        return breached / len(df) * 100

    def _score_risk(self, unhedged: float, total: float, breach_pct: float) -> RiskLevel:
        if total == 0:
            return RiskLevel.LOW
        unhedged_ratio = unhedged / total
        if unhedged_ratio >= RISK_THRESHOLDS["medium"] or breach_pct > 30:
            return RiskLevel.CRITICAL
        if unhedged_ratio >= RISK_THRESHOLDS["low"] or breach_pct > 10:
            return RiskLevel.MEDIUM
        return RiskLevel.LOW

    @staticmethod
    def _risk_emoji(risk: RiskLevel) -> str:
        mapping = {RiskLevel.LOW: "🟢 Low", RiskLevel.MEDIUM: "🟡 Medium", RiskLevel.CRITICAL: "🔴 Critical"}
        return mapping[risk]

    def monthly_fx_trend(self) -> pd.DataFrame:
        """Monthly exposure trend."""
        if self.exposure.empty:
            return pd.DataFrame()
        df = self.exposure.copy()
        df["Month"] = df["Date"].dt.to_period("M").astype(str)
        return df.groupby("Month")["Amount"].apply(lambda x: x.abs().sum()).reset_index(name="Exposure")

    def exposure_waterfall(self) -> pd.DataFrame:
        """Waterfall data for exposure breakdown."""
        by_curr = self.exposure_by_currency()
        if by_curr.empty:
            return pd.DataFrame()
        rows = []
        for _, row in by_curr.iterrows():
            rows.append({"Category": row["Currency"], "Amount": row["Exposure"], "Type": "Exposure"})
            rows.append({"Category": f"{row['Currency']} Hedge", "Amount": -row["Hedged"], "Type": "Hedge"})
        return pd.DataFrame(rows)

    def mtm_trend(self) -> pd.DataFrame:
        """MTM trend over time."""
        if self.exposure.empty:
            return pd.DataFrame()
        df = self.exposure.copy()
        df["Month"] = df["Date"].dt.to_period("M").astype(str)
        closing = self._get_closing_rates()
        df["MTM"] = df.apply(lambda r: r["Amount"] * (closing.get(r["Currency"], r["Rate"]) - r["Rate"]), axis=1)
        return df.groupby("Month")["MTM"].sum().reset_index()

    def _get_closing_rates(self) -> Dict[str, float]:
        """Simulated closing rates (latest rate + small variance per currency)."""
        if self.exposure.empty:
            return {}
        rates = {}
        for currency in self.exposure["Currency"].unique():
            curr = self.exposure[self.exposure["Currency"] == currency]
            latest = curr.sort_values("Date").iloc[-1]["Rate"]
            rates[currency] = latest * (1 + np.random.uniform(-0.02, 0.02))
        return rates

    def currency_heatmap_data(self) -> pd.DataFrame:
        """Pivot data for currency exposure heatmap."""
        if self.exposure.empty:
            return pd.DataFrame()
        df = self.exposure.copy()
        df["Month"] = df["Date"].dt.to_period("M").astype(str)
        pivot = df.pivot_table(
            index="Currency", columns="Month", values="Amount", aggfunc=lambda x: x.abs().sum(), fill_value=0
        )
        return pivot.reset_index()
