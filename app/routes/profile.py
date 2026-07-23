"""
routes/profile.py
-------------------
Self-service pages for logins with role == "employee". An employee
can see ONLY their own record — their profile, their own attendance
history, and their own payslip. They have no access to anyone else's
data, and no access to any of the Admin/HR Viewer pages at all.
"""

from flask import Blueprint, render_template, redirect, url_for, flash, send_file
from flask_login import login_required, current_user
from app.models import Attendance
from app.routes.reports import _build_payslip_pdf

profile_bp = Blueprint("profile", __name__, url_prefix="/profile")


def _require_employee_role():
    """
    Returns a redirect if the current user ISN'T an employee-role
    login (e.g. an Admin accidentally lands here), otherwise None.
    Admin/HR Viewer have their own dashboard — this page is only
    meaningful for employee logins.
    """
    if not current_user.is_employee:
        return redirect(url_for("dashboard.index"))
    if current_user.employee is None:
        # Data integrity edge case: an employee-role login with no
        # linked Employee record (e.g. the Employee row was deleted).
        flash("Your account isn't linked to an employee record. Contact HR.", "danger")
        return redirect(url_for("auth.logout"))
    return None


@profile_bp.route("/")
@login_required
def index():
    redirect_response = _require_employee_role()
    if redirect_response:
        return redirect_response

    employee = current_user.employee
    return render_template("profile/index.html", employee=employee)


@profile_bp.route("/attendance")
@login_required
def attendance_history():
    redirect_response = _require_employee_role()
    if redirect_response:
        return redirect_response

    employee = current_user.employee
    records = (
        Attendance.query.filter_by(employee_id=employee.id)
        .order_by(Attendance.date.desc())
        .limit(60)
        .all()
    )
    present_count = sum(1 for r in records if r.status == "Present")
    absent_count = sum(1 for r in records if r.status == "Absent")
    leave_count = sum(1 for r in records if r.status == "Leave")

    return render_template(
        "profile/attendance.html",
        employee=employee,
        records=records,
        present_count=present_count,
        absent_count=absent_count,
        leave_count=leave_count,
    )


@profile_bp.route("/payslip")
@login_required
def payslip():
    redirect_response = _require_employee_role()
    if redirect_response:
        return redirect_response

    employee = current_user.employee
    buffer = _build_payslip_pdf(employee)
    filename = f"Payslip_{employee.name.replace(' ', '_')}.pdf"
    return send_file(buffer, as_attachment=True, download_name=filename, mimetype="application/pdf")
