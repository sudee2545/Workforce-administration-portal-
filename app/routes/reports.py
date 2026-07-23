"""
routes/reports.py
-------------------
Two report features that make this feel like a real HR tool:

1. Export all employees + salary as an Excel file (openpyxl)
2. Generate a single employee's PDF payslip (reportlab)
"""

import io
from datetime import date
from flask import Blueprint, send_file, render_template
from flask_login import login_required
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from app.models import Employee
from app.utils import log_activity, staff_required

reports_bp = Blueprint("reports", __name__, url_prefix="/reports")


@reports_bp.route("/employees/export")
@login_required
@staff_required
def export_employees_excel():
    """Generates an Excel file listing every employee and their salary."""
    employees = Employee.query.order_by(Employee.name).all()

    wb = Workbook()
    ws = wb.active
    ws.title = "Employees"

    headers = ["Name", "Email", "Phone", "Designation", "Department",
               "Date of Joining", "Salary (₹)", "Status"]
    ws.append(headers)

    # Style the header row so it looks intentional, not a raw data dump
    header_fill = PatternFill(start_color="0B3D63", end_color="0B3D63", fill_type="solid")
    for col_num, _ in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_num)
        cell.font = Font(color="FFFFFF", bold=True)
        cell.fill = header_fill

    for emp in employees:
        ws.append([
            emp.name,
            emp.email,
            emp.phone or "-",
            emp.designation,
            emp.department.name,
            emp.date_of_joining.strftime("%d-%m-%Y") if emp.date_of_joining else "-",
            emp.salary or 0,
            emp.status,
        ])

    # Auto-fit column widths roughly
    for col in ws.columns:
        max_length = max((len(str(cell.value)) for cell in col if cell.value), default=10)
        ws.column_dimensions[col[0].column_letter].width = max_length + 4

    # Write to an in-memory buffer instead of disk — cleaner for a
    # multi-user web app (no leftover files, no filename collisions).
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    log_activity("Exported employee report to Excel")

    filename = f"Workforce-administration-portal{date.today().isoformat()}.xlsx"
    return send_file(
        buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


def _build_payslip_pdf(employee):
    """
    Builds a one-page payslip PDF for the given Employee and returns
    a BytesIO buffer ready to send. Shared by both the admin-facing
    route (any employee) and the employee self-service route (their
    own record only) — written once here instead of duplicated in
    both places.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=20 * mm)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("<b>Workforce Technologies Pvt Ltd</b>", styles["Title"]))
    elements.append(Paragraph("Payslip", styles["Heading2"]))
    elements.append(Paragraph(f"Generated on: {date.today().strftime('%d %B %Y')}", styles["Normal"]))
    elements.append(Spacer(1, 12))

    salary = employee.salary or 0
    # A simple illustrative breakdown — real payroll rules would be more complex
    basic = round(salary * 0.5, 2)
    hra = round(salary * 0.2, 2)
    other_allowance = round(salary - basic - hra, 2)

    info_data = [
        ["Employee Name", employee.name],
        ["Designation", employee.designation],
        ["Department", employee.department.name],
        ["Date of Joining", employee.date_of_joining.strftime("%d-%m-%Y") if employee.date_of_joining else "-"],
        ["Status", employee.status],
    ]
    info_table = Table(info_data, colWidths=[150, 300])
    info_table.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#0b3d63")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 16))

    salary_data = [
        ["Component", "Amount (₹)"],
        ["Basic Pay", f"{basic:,.2f}"],
        ["House Rent Allowance (HRA)", f"{hra:,.2f}"],
        ["Other Allowances", f"{other_allowance:,.2f}"],
        ["Gross Monthly Salary", f"{salary:,.2f}"],
    ]
    salary_table = Table(salary_data, colWidths=[300, 150])
    salary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0b3d63")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("LINEABOVE", (0, -1), (-1, -1), 1, colors.black),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(salary_table)
    elements.append(Spacer(1, 24))
    elements.append(Paragraph(
        "<i>This is a system-generated payslip for demonstration purposes.</i>",
        styles["Normal"],
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer


@reports_bp.route("/payslip/<int:employee_id>")
@login_required
@staff_required
def generate_payslip(employee_id):
    """Generates a one-page PDF payslip for a single employee (Admin/HR only)."""
    employee = Employee.query.get_or_404(employee_id)
    buffer = _build_payslip_pdf(employee)

    log_activity(f"Generated payslip for '{employee.name}'")

    filename = f"Payslip_{employee.name.replace(' ', '_')}.pdf"
    return send_file(buffer, as_attachment=True, download_name=filename, mimetype="application/pdf")
