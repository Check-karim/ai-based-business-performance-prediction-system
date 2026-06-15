from datetime import datetime
from io import BytesIO

from fpdf import FPDF
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

from utils import db


def fetch_report_data():
    stats = db.fetch_one(
        """
        SELECT
            (SELECT COUNT(*) FROM users WHERE role = 'user') AS total_users,
            (SELECT COUNT(*) FROM business_metrics) AS total_metrics,
            (SELECT COUNT(*) FROM predictions) AS total_predictions,
            (SELECT COALESCE(AVG(performance_score), 0) FROM predictions) AS avg_performance
        """
    )
    users = db.fetch_all(
        """
        SELECT u.id, u.name, u.username, u.email, u.created_at,
               COUNT(DISTINCT bm.id) AS metrics_count,
               COUNT(DISTINCT p.id) AS predictions_count
        FROM users u
        LEFT JOIN business_metrics bm ON bm.user_id = u.id
        LEFT JOIN predictions p ON p.user_id = u.id
        WHERE u.role = 'user'
        GROUP BY u.id, u.name, u.username, u.email, u.created_at
        ORDER BY u.created_at DESC
        """
    )
    predictions = db.fetch_all(
        """
        SELECT p.id, u.name, u.username, p.predicted_revenue, p.predicted_profit,
               p.performance_score, p.confidence_score, p.growth_rate, p.created_at
        FROM predictions p
        JOIN users u ON u.id = p.user_id
        ORDER BY p.created_at DESC
        """
    )
    return stats, users, predictions


def _fmt_date(value):
    return value.strftime("%Y-%m-%d") if value else ""


def generate_excel_report():
    stats, users, predictions = fetch_report_data()
    wb = Workbook()

    ws_summary = wb.active
    ws_summary.title = "Summary"
    ws_summary.append(["BizPredict AI - System Report"])
    ws_summary.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M")])
    ws_summary.append([])
    ws_summary.append(["Metric", "Value"])
    ws_summary.append(["Total Users", stats["total_users"]])
    ws_summary.append(["Metrics Submitted", stats["total_metrics"]])
    ws_summary.append(["Predictions Made", stats["total_predictions"]])
    ws_summary.append(["Average Performance Score", round(float(stats["avg_performance"]), 1)])
    ws_summary["A1"].font = Font(bold=True, size=14)

    ws_users = wb.create_sheet("Users")
    ws_users.append(["ID", "Name", "Username", "Email", "Metrics", "Predictions", "Joined"])
    for row in ws_users[1]:
        row.font = Font(bold=True)
    for user in users:
        ws_users.append([
            user["id"],
            user.get("name") or "",
            user["username"],
            user["email"],
            user["metrics_count"],
            user["predictions_count"],
            _fmt_date(user["created_at"]),
        ])

    ws_preds = wb.create_sheet("Predictions")
    ws_preds.append([
        "ID", "Name", "Username", "Pred. Revenue", "Pred. Profit",
        "Score", "Confidence", "Growth %", "Date",
    ])
    for row in ws_preds[1]:
        row.font = Font(bold=True)
    for p in predictions:
        ws_preds.append([
            p["id"],
            p.get("name") or "",
            p["username"],
            float(p["predicted_revenue"]),
            float(p["predicted_profit"]),
            float(p["performance_score"]),
            float(p["confidence_score"]),
            float(p["growth_rate"]),
            _fmt_date(p["created_at"]),
        ])

    for sheet in wb.worksheets:
        for column in sheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                if cell.value is not None:
                    max_length = max(max_length, len(str(cell.value)))
            sheet.column_dimensions[column_letter].width = min(max_length + 2, 40)
            for cell in column:
                cell.alignment = Alignment(vertical="center")

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer


class ReportPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 10, "BizPredict AI - System Report", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9)
        self.cell(0, 6, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")


def generate_pdf_report():
    stats, users, predictions = fetch_report_data()
    pdf = ReportPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    summary_rows = [
        ("Total Users", stats["total_users"]),
        ("Metrics Submitted", stats["total_metrics"]),
        ("Predictions Made", stats["total_predictions"]),
        ("Average Performance Score", f"{float(stats['avg_performance']):.1f}"),
    ]
    for label, value in summary_rows:
        pdf.cell(80, 7, f"{label}:", new_x="RIGHT")
        pdf.cell(0, 7, str(value), new_x="LMARGIN", new_y="NEXT")

    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Registered Users", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(15, 6, "ID", border=1)
    pdf.cell(35, 6, "Name", border=1)
    pdf.cell(30, 6, "Username", border=1)
    pdf.cell(50, 6, "Email", border=1)
    pdf.cell(20, 6, "Metrics", border=1)
    pdf.cell(25, 6, "Predictions", border=1, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 8)
    for user in users:
        pdf.cell(15, 6, str(user["id"]), border=1)
        pdf.cell(35, 6, (user.get("name") or "")[:20], border=1)
        pdf.cell(30, 6, user["username"][:18], border=1)
        pdf.cell(50, 6, user["email"][:28], border=1)
        pdf.cell(20, 6, str(user["metrics_count"]), border=1)
        pdf.cell(25, 6, str(user["predictions_count"]), border=1, new_x="LMARGIN", new_y="NEXT")

    pdf.add_page()
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "All Predictions", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 7)
    headers = ["ID", "User", "Revenue", "Profit", "Score", "Conf.", "Growth", "Date"]
    widths = [10, 35, 28, 28, 18, 18, 20, 25]
    for header, width in zip(headers, widths):
        pdf.cell(width, 6, header, border=1)
    pdf.ln()
    pdf.set_font("Helvetica", "", 7)
    for p in predictions:
        pdf.cell(10, 6, str(p["id"]), border=1)
        pdf.cell(35, 6, (p.get("name") or p["username"])[:22], border=1)
        pdf.cell(28, 6, f"${float(p['predicted_revenue']):,.0f}", border=1)
        pdf.cell(28, 6, f"${float(p['predicted_profit']):,.0f}", border=1)
        pdf.cell(18, 6, str(p["performance_score"]), border=1)
        pdf.cell(18, 6, f"{p['confidence_score']}%", border=1)
        pdf.cell(20, 6, f"{p['growth_rate']}%", border=1)
        pdf.cell(25, 6, _fmt_date(p["created_at"]), border=1)
        pdf.ln()

    buffer = BytesIO()
    pdf.output(buffer)
    buffer.seek(0)
    return buffer
