"""Hedge verification engine."""

from typing import List

import pandas as pd

from src.models import VerificationResult, VerificationStatus


class HedgeVerificationEngine:
    """Validates hedge contracts against underlying exposures."""

    def __init__(self, exposure: pd.DataFrame, hedge: pd.DataFrame):
        self.exposure = exposure
        self.hedge = hedge

    def verify_all(self) -> pd.DataFrame:
        """Run all verification checks and return results DataFrame."""
        results: List[VerificationResult] = []

        if self.hedge.empty:
            return pd.DataFrame(columns=["Contract", "Underlying", "Status", "Variance", "Comments"])

        for _, contract in self.hedge.iterrows():
            result = self._verify_contract(contract)
            results.append(result)

        if self.exposure.empty:
            for r in results:
                r.status = VerificationStatus.INVALID
                r.comments = "No underlying exposure data loaded"

        return pd.DataFrame([
            {
                "Contract": r.contract,
                "Underlying": r.underlying,
                "Status": self._status_icon(r.status) + " " + r.status.value,
                "Variance": f"{r.variance:,.2f}",
                "Comments": r.comments,
            }
            for r in results
        ])

    def _verify_contract(self, contract: pd.Series) -> VerificationResult:
        contract_id = str(contract["Contract ID"])
        currency = contract["Currency"]
        notional = contract["Notional"]
        start = contract["Start Date"]
        end = contract["End Date"]

        matching = self.exposure[self.exposure["Currency"] == currency] if not self.exposure.empty else pd.DataFrame()

        if matching.empty:
            return VerificationResult(
                contract=contract_id,
                underlying="None",
                status=VerificationStatus.INVALID,
                variance=notional,
                comments="No matching currency exposure found",
            )

        total_exposure = matching["Amount"].abs().sum()
        variance = notional - total_exposure

        date_overlap = self._check_date_overlap(matching, start, end)
        currency_match = True
        notional_ok = notional >= total_exposure * 0.8

        issues = []
        if not date_overlap:
            issues.append("Date range does not overlap with exposure dates")
        if abs(variance) > total_exposure * 0.2:
            if variance > 0:
                issues.append("Over-hedging detected")
            else:
                issues.append("Under-hedging detected")

        underlying_ids = ", ".join(matching["Transaction ID"].astype(str).head(3).tolist())
        if len(matching) > 3:
            underlying_ids += f" (+{len(matching) - 3} more)"

        if not issues and notional_ok and date_overlap and currency_match:
            status = VerificationStatus.VALID
            comments = "Contract fully matches underlying exposure"
        elif len(issues) <= 1:
            status = VerificationStatus.PARTIAL
            comments = "; ".join(issues) if issues else "Partial coverage"
        else:
            status = VerificationStatus.INVALID
            comments = "; ".join(issues)

        return VerificationResult(
            contract=contract_id,
            underlying=underlying_ids,
            status=status,
            variance=variance,
            comments=comments,
        )

    @staticmethod
    def _check_date_overlap(exposure: pd.DataFrame, start, end) -> bool:
        if exposure.empty:
            return False
        exp_start = exposure["Date"].min()
        exp_end = exposure["Date"].max()
        return start <= exp_end and end >= exp_start

    @staticmethod
    def _status_icon(status: VerificationStatus) -> str:
        mapping = {
            VerificationStatus.VALID: "✔",
            VerificationStatus.PARTIAL: "⚠",
            VerificationStatus.INVALID: "✖",
        }
        return mapping[status]
