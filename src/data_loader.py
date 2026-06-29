"""Excel import, validation, and data management."""

from __future__ import annotations

import io
from dataclasses import dataclass, field
from typing import Optional

import numpy as np
import pandas as pd

from src.config import EXPOSURE_COLUMNS, HEDGE_COLUMNS


@dataclass
class ValidationResult:
    """Outcome of a file validation pass."""

    valid: bool
    dataframe: Optional[pd.DataFrame] = None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def error_report(self) -> pd.DataFrame:
        rows = [{"Type": "Error", "Message": e} for e in self.errors]
        rows += [{"Type": "Warning", "Message": w} for w in self.warnings]
        return pd.DataFrame(rows)


class DataLoader:
    """Handles Excel upload, validation, and normalization."""

    EXPOSURE_COLS = EXPOSURE_COLUMNS
    HEDGE_COLS = HEDGE_COLUMNS

    @staticmethod
    def _read_excel(source) -> pd.DataFrame:
        return pd.read_excel(source, engine="openpyxl")

    @classmethod
    def validate_exposure(cls, source) -> ValidationResult:
        result = ValidationResult(valid=False)
        try:
            df = cls._read_excel(source)
        except Exception as exc:
            result.errors.append(f"Failed to read file: {exc}")
            return result

        missing = [c for c in cls.EXPOSURE_COLS if c not in df.columns]
        if missing:
            result.errors.append(f"Missing columns: {', '.join(missing)}")
            return result

        df = df[cls.EXPOSURE_COLS].copy()
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        for col in ["Amount", "Rate", "Policy Limit"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        null_rows = df[df.isnull().any(axis=1)]
        if not null_rows.empty:
            result.warnings.append(f"{len(null_rows)} row(s) contain invalid or missing values.")

        if (df["Amount"] <= 0).any():
            result.errors.append("Amount must be positive for all rows.")

        if (df["Rate"] <= 0).any():
            result.errors.append("Rate must be positive for all rows.")

        result.valid = len(result.errors) == 0
        result.dataframe = df.dropna()
        return result

    @classmethod
    def validate_hedge(cls, source) -> ValidationResult:
        result = ValidationResult(valid=False)
        try:
            df = cls._read_excel(source)
        except Exception as exc:
            result.errors.append(f"Failed to read file: {exc}")
            return result

        missing = [c for c in cls.HEDGE_COLS if c not in df.columns]
        if missing:
            result.errors.append(f"Missing columns: {', '.join(missing)}")
            return result

        df = df[cls.HEDGE_COLS].copy()
        df["Start Date"] = pd.to_datetime(df["Start Date"], errors="coerce")
        df["End Date"] = pd.to_datetime(df["End Date"], errors="coerce")
        df["Forward Rate"] = pd.to_numeric(df["Forward Rate"], errors="coerce")
        df["Notional"] = pd.to_numeric(df["Notional"], errors="coerce")

        invalid_dates = df[df["End Date"] < df["Start Date"]]
        if not invalid_dates.empty:
            result.errors.append(f"{len(invalid_dates)} contract(s) have End Date before Start Date.")

        if (df["Notional"] <= 0).any():
            result.errors.append("Notional must be positive for all contracts.")

        result.valid = len(result.errors) == 0
        result.dataframe = df.dropna(subset=["Contract ID", "Currency", "Notional"])
        return result

    @staticmethod
    def to_excel_bytes(df: pd.DataFrame, sheet_name: str = "Report") -> bytes:
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name=sheet_name)
        return buffer.getvalue()


class SessionDataStore:
    """Manages session-scoped data with filtering."""

    @staticmethod
    def get_exposure() -> pd.DataFrame:
        import streamlit as st

        return st.session_state.get("exposure_data", pd.DataFrame())

    @staticmethod
    def get_hedge() -> pd.DataFrame:
        import streamlit as st

        return st.session_state.get("hedge_data", pd.DataFrame())

    @staticmethod
    def filter_exposure(
        df: pd.DataFrame,
        currencies: list[str] | None = None,
        date_range: tuple | None = None,
    ) -> pd.DataFrame:
        if df.empty:
            return df
        out = df.copy()
        if currencies:
            out = out[out["Currency"].isin(currencies)]
        if date_range and len(date_range) == 2:
            start, end = date_range
            out = out[(out["Date"] >= pd.Timestamp(start)) & (out["Date"] <= pd.Timestamp(end))]
        return out

    @staticmethod
    def filter_hedge(df: pd.DataFrame, currencies: list[str] | None = None) -> pd.DataFrame:
        if df.empty:
            return df
        if currencies:
            return df[df["Currency"].isin(currencies)]
        return df

    @staticmethod
    def available_currencies() -> list[str]:
        exp = SessionDataStore.get_exposure()
        hed = SessionDataStore.get_hedge()
        currencies = set()
        if not exp.empty:
            currencies.update(exp["Currency"].dropna().unique())
        if not hed.empty:
            currencies.update(hed["Currency"].dropna().unique())
        return sorted(currencies)

    @staticmethod
    def generate_sample_exposure(n: int = 50) -> pd.DataFrame:
        rng = np.random.default_rng(42)
        entities = ["CAP Holdings", "CAP Europe", "CAP Asia", "CAP Americas"]
        currencies = ["USD", "EUR", "GBP", "JPY", "CHF", "AUD"]
        rows = []
        for i in range(n):
            ccy = rng.choice(currencies)
            rows.append(
                {
                    "Transaction ID": f"TXN-{1000 + i}",
                    "Entity": rng.choice(entities),
                    "Currency": ccy,
                    "Amount": round(rng.uniform(100_000, 5_000_000), 2),
                    "Rate": round(rng.uniform(0.85, 155.0), 4),
                    "Date": pd.Timestamp("2025-01-01") + pd.Timedelta(days=int(rng.integers(0, 365))),
                    "Policy Limit": round(rng.uniform(2_000_000, 8_000_000), 2),
                }
            )
        return pd.DataFrame(rows)

    @staticmethod
    def generate_sample_hedge(n: int = 20) -> pd.DataFrame:
        rng = np.random.default_rng(99)
        currencies = ["USD", "EUR", "GBP", "JPY", "CHF", "AUD"]
        types = ["Forward", "Swap", "Option", "NDF"]
        rows = []
        for i in range(n):
            start = pd.Timestamp("2025-01-01") + pd.Timedelta(days=int(rng.integers(0, 200)))
            end = start + pd.Timedelta(days=int(rng.integers(30, 180)))
            rows.append(
                {
                    "Contract ID": f"HDG-{2000 + i}",
                    "Currency": rng.choice(currencies),
                    "Contract Type": rng.choice(types),
                    "Forward Rate": round(rng.uniform(0.9, 150.0), 4),
                    "Notional": round(rng.uniform(200_000, 4_000_000), 2),
                    "Start Date": start,
                    "End Date": end,
                }
            )
        return pd.DataFrame(rows)
