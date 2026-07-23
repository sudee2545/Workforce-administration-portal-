"""
routes/dashboard.py
--------------------
The landing page after login — shows quick stats about the company.
"""

from flask import Blueprint, render_template
from flask_login import login_required
from app.models import Employee, Department
from sqlalchemy import func
from app import db
from app.utils import staff_required

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@login_required
@staff_required
def index():
    total_employees = Employee.query.count()
    active_employees = Employee.query.filter_by(status="Active").count()
    inactive_employees = total_employees - active_employees
    total_departments = Department.query.count()

    # Group employees by department and count them — similar to
    # SQL: SELECT department_id, COUNT(*) FROM employee GROUP BY department_id
    dept_counts = (
        db.session.query(Department.name, func.count(Employee.id))
        .outerjoin(Employee, Employee.department_id == Department.id)
        .group_by(Department.name)
        .all()
    )

    recent_employees = Employee.query.order_by(Employee.id.desc()).limit(5).all()

    # Data formatted for Chart.js (passed as simple lists, converted to
    # JSON in the template with the |tojson filter)
    chart_labels = [name for name, _ in dept_counts]
    chart_values = [count for _, count in dept_counts]

    return render_template(
        "dashboard.html",
        total_employees=total_employees,
        active_employees=active_employees,
        inactive_employees=inactive_employees,
        total_departments=total_departments,
        dept_counts=dept_counts,
        recent_employees=recent_employees,
        chart_labels=chart_labels,
        chart_values=chart_values,
    )
