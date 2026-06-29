"""Import validation service."""

from typing import Tuple

import pandas as pd

from src.config import EXPOSURE_COLUMNS, HEDGE_COLUMNS


class ImportValidator:
    """Validates uploaded Excel data against expected schemas."""

    @staticmethod
    def validate_exposure(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Validate exposure data. Returns (valid_df, error_df)."""
        errors = []
        missing_cols = [c for c in EXPOSURE_COLUMNS if c not in df.columns]
        if missing_cols:
            for col in missing_cols:
                errors.append({"Row": "ALL", "Column": col, "Error": f"Missing required column: {col}"})
            return pd.DataFrame(), pd.DataFrame(errors)

        valid_rows = []
        for idx, row in df.iterrows():
            row_errors = []
            if pd.isna(row.get("Transaction ID")):
                row_errors.append("Transaction ID is required")
            if pd.isna(row.get("Currency")):
                row_errors.append("Currency is required")
            try:
                float(row.get("Amount", 0))
            except (TypeError, ValueError):
                row_errors.append("Amount must be numeric")
            try:
                float(row.get("Rate", 0))
            except (TypeError, ValueError):
                row_errors.append("Rate must be numeric")
            try:
                pd.to_datetime(row.get("Date"))
            except Exception:
                row_errors.append("Invalid date format")

            if row_errors:
                for err in row_errors:
                    errors.append({"Row": idx + 2, "Column": "—", "Error": err})
            else:
                valid_rows.append(row)

        valid_df = pd.DataFrame(valid_rows) if valid_rows else pd.DataFrame(columns=EXPOSURE_COLUMNS)
        if not valid_df.empty:
            valid_df["Date"] = pd.to_datetime(valid_df["Date"])
            valid_df["Amount"] = valid_df["Amount"].astype(float)
            valid_df["Rate"] = valid_df["Rate"].astype(float)
            valid_df["Policy Limit"] = pd.to_numeric(valid_df["Policy Limit"], errors="coerce").fillna(0)

        error_df = pd.DataFrame(errors) if errors else pd.DataFrame(columns=["Row", "Column", "Error"])
        return valid_df, error_df

    @staticmethod
    def validate_hedge(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Validate hedge contract data. Returns (valid_df, error_df)."""
        errors = []
        missing_cols = [c for c in HEDGE_COLUMNS if c not in df.columns]
        if missing_cols:
            for col in missing_cols:
                errors.append({"Row": "ALL", "Column": col, "Error": f"Missing required column: {col}"})
            return pd.DataFrame(), pd.DataFrame(errors)

        valid_rows = []
        for idx, row in df.iterrows():
            row_errors = []
            if pd.isna(row.get("Contract ID")):
                row_errors.append("Contract ID is required")
            if pd.isna(row.get("Currency")):
                row_errors.append("Currency is required")
            try:
                float(row.get("Notional", 0))
            except (TypeError, ValueError):
                row_errors.append("Notional must be numeric")
            try:
                pd.to_datetime(row.get("Start Date"))
                pd.to_datetime(row.get("End Date"))
            except Exception:
                row_errors.append("Invalid date format")

            if row_errors:
                for err in row_errors:
                    errors.append({"Row": idx + 2, "Column": "—", "Error": err})
            else:
                valid_rows.append(row)

        valid_df = pd.DataFrame(valid_rows) if valid_rows else pd.DataFrame(columns=HEDGE_COLUMNS)
        if not valid_df.empty:
            valid_df["Start Date"] = pd.to_datetime(valid_df["Start Date"])
            valid_df["End Date"] = pd.to_datetime(valid_df["End Date"])
            valid_df["Notional"] = valid_df["Notional"].astype(float)
            valid_df["Forward Rate"] = pd.to_numeric(valid_df["Forward Rate"], errors="coerce").fillna(0)

        error_df = pd.DataFrame(errors) if errors else pd.DataFrame(columns=["Row", "Column", "Error"])
        return valid_df, error_df
