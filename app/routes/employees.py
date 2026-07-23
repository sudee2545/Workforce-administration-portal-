"""
routes/employees.py
---------------------
Full CRUD for employees, upgraded with:
- Search + filter (department, status) + pagination
- Photo upload
- Role-based access (only admins can add/edit/delete)
- Activity logging
- Minimum required columns: Name, Email, Designation, Department,
  Date of Joining. Phone, Salary, and Photo are optional.
"""

import os
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required
from werkzeug.utils import secure_filename
from app import db
from app.models import Employee, Department, User
from app.utils import admin_required, log_activity, allowed_photo, staff_required, generate_temp_password
from app.email_utils import send_welcome_email

employees_bp = Blueprint("employees", __name__, url_prefix="/employees")


def _save_photo(file_storage):
    """Saves an uploaded photo and returns its stored filename, or None."""
    if not file_storage or file_storage.filename == "":
        return None
    if not allowed_photo(file_storage.filename):
        raise ValueError("Only image files (png, jpg, jpeg, gif) are allowed for photos.")

    # Prefix with a timestamp so two employees uploading "photo.jpg" don't collide
    filename = secure_filename(file_storage.filename)
    unique_name = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}_{filename}"
    save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)
    file_storage.save(save_path)
    return unique_name


@employees_bp.route("/")
@login_required
@staff_required
def list_employees():
    query = request.args.get("q", "").strip()
    department_id = request.args.get("department_id", type=int)
    status = request.args.get("status", "").strip()
    page = request.args.get("page", 1, type=int)

    employees_query = Employee.query

    if query:
        employees_query = employees_query.filter(Employee.name.ilike(f"%{query}%"))
    if department_id:
        employees_query = employees_query.filter(Employee.department_id == department_id)
    if status:
        employees_query = employees_query.filter(Employee.status == status)

    employees_query = employees_query.order_by(Employee.name)
    pagination = employees_query.paginate(page=page, per_page=10, error_out=False)

    departments = Department.query.order_by(Department.name).all()

    return render_template(
        "employees/list.html",
        pagination=pagination,
        employees=pagination.items,
        query=query,
        departments=departments,
        selected_department_id=department_id,
        selected_status=status,
    )


@employees_bp.route("/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_employee():
    departments = Department.query.order_by(Department.name).all()

    if request.method == "POST":
        try:
            # --- Minimum required columns ---
            name = request.form["name"].strip()
            email = request.form["email"].strip()
            designation = request.form["designation"].strip()
            department_id = int(request.form["department_id"])
            date_of_joining = datetime.strptime(
                request.form["date_of_joining"], "%Y-%m-%d"
            ).date()

            if not name or not email or not designation:
                raise ValueError("Name, email, and designation cannot be empty.")

            # --- Optional columns ---
            phone = request.form.get("phone", "").strip() or None
            salary_raw = request.form.get("salary", "").strip()
            salary = float(salary_raw) if salary_raw else None
            status = request.form.get("status", "Active")

            if Employee.query.filter_by(email=email).first():
                flash("An employee with this email already exists.", "danger")
                return render_template(
                    "employees/add.html",
                    departments=departments,
                    form_data=request.form,
                    employee=None,
                    form_action=url_for("employees.add_employee"),
                )

            if User.query.filter_by(username=email).first():
                flash("A login account with this email already exists as the username.", "danger")
                return render_template(
                    "employees/add.html",
                    departments=departments,
                    form_data=request.form,
                    employee=None,
                    form_action=url_for("employees.add_employee"),
                )

            photo_filename = _save_photo(request.files.get("photo"))

            new_employee = Employee(
                name=name,
                email=email,
                phone=phone,
                designation=designation,
                department_id=department_id,
                salary=salary,
                date_of_joining=date_of_joining,
                status=status,
                photo_filename=photo_filename,
            )
            db.session.add(new_employee)
            db.session.commit()
            log_activity(f"Added employee '{name}'")

            # Automatically create a self-service login for this employee,
            # so they can log in and see their own profile/attendance/
            # payslip — without ever seeing anyone else's data.
            temp_password = generate_temp_password()
            login_username = email  # employee's email doubles as their username

            new_login = User(
                username=login_username,
                email=email,
                role="employee",
                employee_id=new_employee.id,
            )
            new_login.set_password(temp_password)
            db.session.add(new_login)
            db.session.commit()

            login_url = url_for("auth.login", _external=True)
            email_sent, email_error = send_welcome_email(
                to_email=email,
                name=name,
                username=login_username,
                password=temp_password,
                login_url=login_url,
                role_label="Employee (self-service)",
            )

            if email_sent:
                flash(f"Employee '{name}' added, and login credentials were emailed to them.", "success")
            else:
                # Email isn't configured or failed — don't lose the
                # credentials silently. Show them to the admin so they
                # can be shared manually instead.
                flash(
                    f"Employee '{name}' added. Could not email credentials ({email_error}). "
                    f"Share these manually — Username: {login_username} / Password: {temp_password}",
                    "warning",
                )

            return redirect(url_for("employees.list_employees"))

        except (KeyError, ValueError) as e:
            flash(f"Please check your input: {e}", "danger")

    return render_template(
        "employees/add.html",
        departments=departments,
        form_data={},
        employee=None,
        form_action=url_for("employees.add_employee"),
    )


@employees_bp.route("/<int:employee_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    departments = Department.query.order_by(Department.name).all()

    if request.method == "POST":
        try:
            employee.name = request.form["name"].strip()
            employee.email = request.form["email"].strip()
            employee.designation = request.form["designation"].strip()
            employee.department_id = int(request.form["department_id"])
            employee.date_of_joining = datetime.strptime(
                request.form["date_of_joining"], "%Y-%m-%d"
            ).date()

            if not employee.name or not employee.email or not employee.designation:
                raise ValueError("Name, email, and designation cannot be empty.")

            employee.phone = request.form.get("phone", "").strip() or None
            salary_raw = request.form.get("salary", "").strip()
            employee.salary = float(salary_raw) if salary_raw else None
            employee.status = request.form.get("status", "Active")

            new_photo = _save_photo(request.files.get("photo"))
            if new_photo:
                employee.photo_filename = new_photo

            db.session.commit()
            log_activity(f"Updated employee '{employee.name}'")
            flash(f"Employee '{employee.name}' updated successfully.", "success")
            return redirect(url_for("employees.list_employees"))

        except (KeyError, ValueError) as e:
            flash(f"Please check your input: {e}", "danger")

    return render_template(
        "employees/edit.html",
        employee=employee,
        departments=departments,
        form_action=url_for("employees.edit_employee", employee_id=employee.id),
    )


@employees_bp.route("/<int:employee_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    name = employee.name

    # An employee can have a linked self-service login (User with
    # role='employee'). Delete that too, otherwise it would either be
    # left orphaned (SQLite) or block the delete with a foreign key
    # error (Postgres, which enforces this strictly).
    if employee.user_account:
        db.session.delete(employee.user_account)

    db.session.delete(employee)
    db.session.commit()
    log_activity(f"Deleted employee '{name}'")
    flash(f"Employee '{name}' deleted.", "info")
    return redirect(url_for("employees.list_employees"))


@employees_bp.route("/<int:employee_id>")
@login_required
@staff_required
def view_employee(employee_id):
    employee = Employee.query.get_or_404(employee_id)
    return render_template("employees/view.html", employee=employee)
