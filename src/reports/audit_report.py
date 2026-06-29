"""Audit report generation with Excel and PDF export."""

from __future__ import annotations

import io
from datetime import datetime
from pathlib import Path

import pandas as pd
from fpdf import FPDF

from src.analytics.exposure import ExposureAnalyzer
from src.analytics.hedge_verification import HedgeVerifier
from src.analytics.mtm import MTMAnalyzer
from src.analytics.risk_detection import RiskDetector
from src.config import ASSETS_DIR, BRAND
from src.data_loader import DataLoader


class AuditReportGenerator:
    """Generates executive audit reports."""

    def __init__(
        self,
        exposure: pd.DataFrame,
        hedge: pd.DataFrame,
        prepared_by: str = "Treasury Analytics Team",
    ):
        self.exposure = exposure
        self.hedge = hedge
        self.prepared_by = prepared_by
        self.timestamp = datetime.now()

    def executive_summary(self) -> dict:
        analyzer = ExposureAnalyzer(self.exposure, self.hedge)
        mtm = MTMAnalyzer(self.exposure, self.hedge)
        risk = RiskDetector(self.exposure, self.hedge)
        verifier = HedgeVerifier(self.exposure, self.hedge)

        summary = analyzer.compute_summary()
        eff = mtm.effectiveness()
        alerts = risk.detect()
        verification = verifier.verify()

        return {
            "generated_at": self.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "prepared_by": self.prepared_by,
            "total_exposure": summary["total_exposure"],
            "hedge_ratio": summary["hedge_ratio"],
            "unhedged": summary["unhedged_exposure"],
            "mtm_total": eff["total_mtm"],
            "effectiveness": eff["effectiveness_ratio"],
            "effectiveness_status": eff["label"],
            "alert_count": len(alerts),
            "critical_alerts": (alerts["Severity"] == "Critical").sum() if not alerts.empty else 0,
            "verification_issues": (
                (verification["Status"] != "✔ Valid").sum() if not verification.empty else 0
            ),
            "recommendations": self._recommendations(summary, alerts, eff),
        }

    def _recommendations(self, summary: dict, alerts: pd.DataFrame, eff: dict) -> list[str]:
        recs = []
        if summary["hedge_ratio"] < 70:
            recs.append("Increase hedge coverage to meet minimum 70% policy threshold.")
        if summary["breach_count"] > 0:
            recs.append(f"Review {summary['breach_count']} policy breach(es) and obtain treasury approval.")
        if not alerts.empty and (alerts["Severity"] == "Critical").any():
            recs.append("Address critical risk alerts before next reporting cycle.")
        if eff["status"] == "Red":
            recs.append("Hedge effectiveness below threshold - redesign hedge program.")
        if not recs:
            recs.append("Portfolio within policy parameters. Continue monitoring.")
        return recs

    def exception_report(self) -> pd.DataFrame:
        risk = RiskDetector(self.exposure, self.hedge)
        verifier = HedgeVerifier(self.exposure, self.hedge)
        alerts = risk.detect()
        verification = verifier.verify()
        bad_verify = verification[verification["Status"] != "✔ Valid"] if not verification.empty else pd.DataFrame()

        frames = []
        if not alerts.empty:
            alerts_copy = alerts.copy()
            alerts_copy["Source"] = "Risk Engine"
            frames.append(alerts_copy)
        if not bad_verify.empty:
            bad_verify = bad_verify.copy()
            bad_verify["Source"] = "Hedge Verification"
            bad_verify["Severity"] = "Medium"
            bad_verify["Rule"] = bad_verify["Status"]
            bad_verify["Detail"] = bad_verify["Comments"]
            frames.append(bad_verify[["Severity", "Rule", "Detail", "Source"]])

        if not frames:
            return pd.DataFrame(columns=["Severity", "Rule", "Detail", "Source"])
        return pd.concat(frames, ignore_index=True)

    def to_excel_bytes(self) -> bytes:
        summary = self.executive_summary()
        exceptions = self.exception_report()
        risk_matrix = RiskDetector(self.exposure, self.hedge).risk_matrix()
        exposure_detail = ExposureAnalyzer(self.exposure, self.hedge).detail_table()

        summary_df = pd.DataFrame([summary])
        recs_df = pd.DataFrame({"Recommendation": summary["recommendations"]})

        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            summary_df.to_excel(writer, index=False, sheet_name="Executive Summary")
            recs_df.to_excel(writer, index=False, sheet_name="Recommendations")
            exceptions.to_excel(writer, index=False, sheet_name="Exceptions")
            risk_matrix.to_excel(writer, index=False, sheet_name="Risk Matrix")
            exposure_detail.to_excel(writer, index=False, sheet_name="Exposure Detail")
        return buffer.getvalue()

    def to_pdf_bytes(self) -> bytes:
        summary = self.executive_summary()
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        logo_path = ASSETS_DIR / "logo.png"
        if not logo_path.exists():
            logo_path = ASSETS_DIR / "logo.svg"
        if logo_path.exists() and logo_path.suffix.lower() == ".png":
            pdf.image(str(logo_path), x=10, y=10, w=25)

        pdf.set_font("Helvetica", "B", 18)
        pdf.set_text_color(26, 71, 184)
        pdf.cell(0, 20, "FX Shield - Audit Report", ln=True, align="C")
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 8, f"Generated: {summary['generated_at']}", ln=True, align="C")
        pdf.cell(0, 8, f"Prepared By: {summary['prepared_by']}", ln=True, align="C")
        pdf.ln(10)

        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 10, "Executive Summary", ln=True)
        pdf.set_font("Helvetica", "", 11)

        metrics = [
            ("Total FX Exposure", f"${summary['total_exposure']:,.0f}"),
            ("Hedge Ratio", f"{summary['hedge_ratio']:.1f}%"),
            ("Unhedged Exposure", f"${summary['unhedged']:,.0f}"),
            ("MTM Total", f"${summary['mtm_total']:,.0f}"),
            ("Effectiveness", f"{summary['effectiveness']:.1f}% ({summary['effectiveness_status']})"),
            ("Risk Alerts", str(summary["alert_count"])),
            ("Critical Alerts", str(summary["critical_alerts"])),
        ]
        for label, value in metrics:
            pdf.cell(0, 8, f"{label}: {value}", ln=True)

        pdf.ln(5)
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Recommendations", ln=True)
        pdf.set_font("Helvetica", "", 11)
        for i, rec in enumerate(summary["recommendations"], 1):
            safe_rec = rec.replace("\u2014", "-").replace("\u2013", "-")
            pdf.multi_cell(w=190, h=8, text=f"{i}. {safe_rec}")

        pdf.ln(5)
        pdf.set_font("Helvetica", "I", 9)
        pdf.set_text_color(150, 150, 150)
        pdf.cell(0, 8, "CAP AI | FX Shield Treasury Analytics Platform", ln=True, align="C")

        out = pdf.output()
        return bytes(out) if isinstance(out, bytearray) else out
