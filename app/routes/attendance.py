"""
routes/attendance.py
----------------------
Simple daily attendance tracking:
- Admin marks Present/Absent/Leave for each active employee on a given date
- Anyone logged in can view an employee's attendance history + monthly summary
"""

from datetime import date, datetime
from collections import Counter
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from app import db
from app.models import Employee, Attendance
from app.utils import admin_required, log_activity, staff_required

attendance_bp = Blueprint("attendance", __name__, url_prefix="/attendance")


@attendance_bp.route("/mark", methods=["GET", "POST"])
@login_required
@admin_required
def mark_attendance():
    selected_date_str = request.values.get("date", date.today().isoformat())
    selected_date = datetime.strptime(selected_date_str, "%Y-%m-%d").date()

    employees = Employee.query.filter_by(status="Active").order_by(Employee.name).all()

    # Load any attendance already marked for this date, keyed by employee_id
    existing = {
        a.employee_id: a.status
        for a in Attendance.query.filter_by(date=selected_date).all()
    }

    if request.method == "POST":
        for emp in employees:
            status_value = request.form.get(f"status_{emp.id}")
            if not status_value:
                continue

            record = Attendance.query.filter_by(employee_id=emp.id, date=selected_date).first()
            if record:
                record.status = status_value
            else:
                record = Attendance(employee_id=emp.id, date=selected_date, status=status_value)
                db.session.add(record)

        db.session.commit()
        log_activity(f"Marked attendance for {selected_date.isoformat()}")
        flash(f"Attendance saved for {selected_date.strftime('%d %b %Y')}.", "success")
        return redirect(url_for("attendance.mark_attendance", date=selected_date_str))

    return render_template(
        "attendance/mark.html",
        employees=employees,
        existing=existing,
        selected_date=selected_date_str,
    )


@attendance_bp.route("/history")
@login_required
@staff_required
def history():
    employee_id = request.args.get("employee_id", type=int)
    employees = Employee.query.order_by(Employee.name).all()

    records = []
    summary = {}
    selected_employee = None

    if employee_id:
        selected_employee = Employee.query.get_or_404(employee_id)
        records = (
            Attendance.query.filter_by(employee_id=employee_id)
            .order_by(Attendance.date.desc())
            .limit(60)
            .all()
        )
        counts = Counter(r.status for r in records)
        summary = {
            "Present": counts.get("Present", 0),
            "Absent": counts.get("Absent", 0),
            "Leave": counts.get("Leave", 0),
        }

    return render_template(
        "attendance/history.html",
        employees=employees,
        records=records,
        summary=summary,
        selected_employee=selected_employee,
    )
