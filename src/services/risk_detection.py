"""Speculative exposure detection rules engine."""

from typing import List

import pandas as pd

from src.models import AlertSeverity, RiskAlert


class RiskDetectionEngine:
    """Rules engine for speculative exposure and policy violations."""

    RULES = [
        "Exposure without underlying",
        "Over-hedging",
        "Under-hedging",
        "Policy violation",
        "Contract mismatch",
    ]

    def __init__(self, exposure: pd.DataFrame, hedge: pd.DataFrame):
        self.exposure = exposure
        self.hedge = hedge

    def detect_all(self) -> List[RiskAlert]:
        """Run all detection rules."""
        alerts: List[RiskAlert] = []
        alerts.extend(self._detect_policy_violations())
        alerts.extend(self._detect_under_hedging())
        alerts.extend(self._detect_over_hedging())
        alerts.extend(self._detect_contract_mismatch())
        alerts.extend(self._detect_unhedged_exposure())
        return alerts

    def to_dataframe(self, alerts: List[RiskAlert]) -> pd.DataFrame:
        """Convert alerts to display DataFrame."""
        if not alerts:
            return pd.DataFrame(columns=["Severity", "Rule", "Message", "Entity", "Currency", "Amount"])
        return pd.DataFrame([
            {
                "Severity": a.severity.value,
                "Rule": a.rule,
                "Message": a.message,
                "Entity": a.entity,
                "Currency": a.currency,
                "Amount": a.amount,
            }
            for a in alerts
        ])

    def _detect_policy_violations(self) -> List[RiskAlert]:
        alerts = []
        if self.exposure.empty:
            return alerts
        for _, row in self.exposure.iterrows():
            limit = row.get("Policy Limit", 0)
            if limit > 0 and abs(row["Amount"]) > limit:
                alerts.append(RiskAlert(
                    rule="Policy violation",
                    severity=AlertSeverity.CRITICAL,
                    message=f"Exposure {row['Transaction ID']} exceeds policy limit ({limit:,.0f})",
                    entity=str(row["Entity"]),
                    currency=str(row["Currency"]),
                    amount=float(row["Amount"]),
                ))
        return alerts

    def _detect_under_hedging(self) -> List[RiskAlert]:
        alerts = []
        if self.exposure.empty:
            return alerts
        hedge_by_curr = self.hedge.groupby("Currency")["Notional"].sum().to_dict() if not self.hedge.empty else {}
        for currency in self.exposure["Currency"].unique():
            exp = self.exposure[self.exposure["Currency"] == currency]["Amount"].abs().sum()
            hedged = hedge_by_curr.get(currency, 0)
            if exp > 0 and hedged / exp < 0.5:
                alerts.append(RiskAlert(
                    rule="Under-hedging",
                    severity=AlertSeverity.MEDIUM,
                    message=f"{currency}: Only {hedged/exp*100:.0f}% hedged",
                    currency=currency,
                    amount=exp - hedged,
                ))
        return alerts

    def _detect_over_hedging(self) -> List[RiskAlert]:
        alerts = []
        if self.hedge.empty or self.exposure.empty:
            return alerts
        exp_by_curr = self.exposure.groupby("Currency")["Amount"].apply(lambda x: x.abs().sum()).to_dict()
        for currency in self.hedge["Currency"].unique():
            hedged = self.hedge[self.hedge["Currency"] == currency]["Notional"].sum()
            exp = exp_by_curr.get(currency, 0)
            if exp > 0 and hedged > exp * 1.2:
                alerts.append(RiskAlert(
                    rule="Over-hedging",
                    severity=AlertSeverity.MEDIUM,
                    message=f"{currency}: Hedge exceeds exposure by {(hedged/exp-1)*100:.0f}%",
                    currency=currency,
                    amount=hedged - exp,
                ))
        return alerts

    def _detect_contract_mismatch(self) -> List[RiskAlert]:
        alerts = []
        if self.hedge.empty:
            return alerts
        exp_currencies = set(self.exposure["Currency"].unique()) if not self.exposure.empty else set()
        for _, row in self.hedge.iterrows():
            if row["Currency"] not in exp_currencies:
                alerts.append(RiskAlert(
                    rule="Contract mismatch",
                    severity=AlertSeverity.CRITICAL,
                    message=f"Contract {row['Contract ID']} has no matching {row['Currency']} exposure",
                    currency=str(row["Currency"]),
                    amount=float(row["Notional"]),
                ))
        return alerts

    def _detect_unhedged_exposure(self) -> List[RiskAlert]:
        alerts = []
        if self.exposure.empty:
            return alerts
        hedge_currencies = set(self.hedge["Currency"].unique()) if not self.hedge.empty else set()
        for currency in self.exposure["Currency"].unique():
            if currency not in hedge_currencies:
                total = self.exposure[self.exposure["Currency"] == currency]["Amount"].abs().sum()
                alerts.append(RiskAlert(
                    rule="Exposure without underlying",
                    severity=AlertSeverity.LOW,
                    message=f"{currency}: No hedge contracts found",
                    currency=currency,
                    amount=total,
                ))
        return alerts
