"""Audit report generation with Excel and PDF export."""

import io
from datetime import datetime
from typing import Optional

import pandas as pd

from src.config import APP_TITLE, COMPANY_NAME, LOGO_PATH
from src.services.analytics import AnalyticsEngine
from src.services.risk_detection import RiskDetectionEngine


class ReportGenerator:
    """Generates executive audit reports."""

    def __init__(self, exposure: pd.DataFrame, hedge: pd.DataFrame, prepared_by: str = "Treasury Team"):
        self.exposure = exposure
        self.hedge = hedge
        self.prepared_by = prepared_by
        self.engine = AnalyticsEngine(exposure, hedge)
        self.risk_engine = RiskDetectionEngine(exposure, hedge)
        self.timestamp = datetime.now()

    def executive_summary(self) -> dict:
        """Build executive summary dict."""
        kpis = self.engine.compute_kpis()
        alerts = self.risk_engine.detect_all()
        critical = sum(1 for a in alerts if a.severity.value == "Critical")

        return {
            "Report Title": f"{APP_TITLE} - Executive Audit Report",
            "Company": COMPANY_NAME,
            "Prepared By": self.prepared_by,
            "Generated": self.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "Total FX Exposure": f"${kpis.total_exposure:,.2f}",
            "Hedged Exposure": f"${kpis.hedged_exposure:,.2f}",
            "Unhedged Exposure": f"${kpis.unhedged_exposure:,.2f}",
            "Hedge Ratio": f"{kpis.hedge_ratio:.1f}%",
            "MTM Gain/Loss": f"${kpis.mtm_gain_loss:,.2f}",
            "Policy Breaches": str(kpis.policy_breaches),
            "Critical Alerts": str(critical),
        }

    def exception_report(self) -> pd.DataFrame:
        """Generate exception report from risk alerts."""
        alerts = self.risk_engine.detect_all()
        return self.risk_engine.to_dataframe(alerts)

    def recommendations(self) -> list:
        """Generate actionable recommendations."""
        kpis = self.engine.compute_kpis()
        recs = []

        if kpis.hedge_ratio < 70:
            recs.append("Increase hedge coverage to meet minimum 70% policy threshold.")
        if kpis.policy_breaches > 0:
            recs.append(f"Review {kpis.policy_breaches} policy breach(es) and obtain treasury approval.")
        if kpis.unhedged_exposure > kpis.total_exposure * 0.3:
            recs.append("Significant unhedged exposure detected - consider forward contracts.")
        if kpis.mtm_gain_loss < -100000:
            recs.append("Material MTM loss - evaluate hedge effectiveness and accounting treatment.")
        if not recs:
            recs.append("FX exposure within acceptable parameters. Continue monitoring.")

        return recs

    def to_excel(self) -> bytes:
        """Export full report to Excel bytes."""
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            summary_df = pd.DataFrame(list(self.executive_summary().items()), columns=["Metric", "Value"])
            summary_df.to_excel(writer, sheet_name="Executive Summary", index=False)

            exp_analysis = self.engine.exposure_analysis_table()
            if not exp_analysis.empty:
                exp_analysis.to_excel(writer, sheet_name="Exposure Analysis", index=False)

            exceptions = self.exception_report()
            if not exceptions.empty:
                exceptions.to_excel(writer, sheet_name="Exceptions", index=False)

            recs_df = pd.DataFrame({"Recommendation": self.recommendations()})
            recs_df.to_excel(writer, sheet_name="Recommendations", index=False)

        buffer.seek(0)
        return buffer.getvalue()

    def to_pdf(self) -> bytes:
        """Export report to PDF bytes."""
        try:
            from fpdf import FPDF
        except ImportError:
            return b"PDF export requires fpdf2 package."

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        if LOGO_PATH.exists() and LOGO_PATH.suffix.lower() in {".png", ".jpg", ".jpeg"}:
            pdf.image(str(LOGO_PATH), x=10, y=10, w=30)

        pdf.set_font("Helvetica", "B", 18)
        pdf.cell(0, 20, f"{APP_TITLE} - Audit Report", ln=True, align="C")
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 8, f"Generated: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align="C")
        pdf.cell(0, 8, f"Prepared By: {self.prepared_by}", ln=True, align="C")
        pdf.ln(10)

        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Executive Summary", ln=True)
        pdf.set_font("Helvetica", "", 10)
        for key, val in self.executive_summary().items():
            pdf.cell(0, 7, f"{key}: {val}", ln=True)

        pdf.ln(5)
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "Recommendations", ln=True)
        pdf.set_font("Helvetica", "", 10)
        for i, rec in enumerate(self.recommendations(), 1):
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(pdf.epw, 7, f"{i}. {rec}")

        return bytes(pdf.output())
