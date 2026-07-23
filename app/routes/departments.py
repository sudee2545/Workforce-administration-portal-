"""
routes/departments.py
-----------------------
CRUD for departments. Same pattern as employees.py, just simpler —
this is the exact exercise suggested in the earlier README.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from app import db
from app.models import Department, Employee
from app.utils import admin_required, log_activity, staff_required

departments_bp = Blueprint("departments", __name__, url_prefix="/departments")


@departments_bp.route("/")
@login_required
@staff_required
def list_departments():
    departments = Department.query.order_by(Department.name).all()
    # Attach employee count to each department for display
    dept_data = [(d, Employee.query.filter_by(department_id=d.id).count()) for d in departments]
    return render_template("departments/list.html", dept_data=dept_data)


@departments_bp.route("/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_department():
    if request.method == "POST":
        name = request.form.get("name", "").strip()

        if not name:
            flash("Department name is required.", "danger")
        elif Department.query.filter_by(name=name).first():
            flash(f"Department '{name}' already exists.", "danger")
        else:
            dept = Department(name=name)
            db.session.add(dept)
            db.session.commit()
            log_activity(f"Added department '{name}'")
            flash(f"Department '{name}' added successfully.", "success")
            return redirect(url_for("departments.list_departments"))

    return render_template("departments/add.html")


@departments_bp.route("/<int:department_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_department(department_id):
    department = Department.query.get_or_404(department_id)

    if request.method == "POST":
        new_name = request.form.get("name", "").strip()
        if not new_name:
            flash("Department name is required.", "danger")
        elif Department.query.filter(Department.name == new_name, Department.id != department_id).first():
            flash(f"Another department is already named '{new_name}'.", "danger")
        else:
            old_name = department.name
            department.name = new_name
            db.session.commit()
            log_activity(f"Renamed department '{old_name}' to '{new_name}'")
            flash("Department updated successfully.", "success")
            return redirect(url_for("departments.list_departments"))

    return render_template("departments/edit.html", department=department)


@departments_bp.route("/<int:department_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_department(department_id):
    department = Department.query.get_or_404(department_id)

    employee_count = Employee.query.filter_by(department_id=department_id).count()
    if employee_count > 0:
        flash(
            f"Cannot delete '{department.name}' — {employee_count} employee(s) "
            f"are still assigned to it. Reassign them first.",
            "danger",
        )
        return redirect(url_for("departments.list_departments"))

    name = department.name
    db.session.delete(department)
    db.session.commit()
    log_activity(f"Deleted department '{name}'")
    flash(f"Department '{name}' deleted.", "info")
    return redirect(url_for("departments.list_departments"))
