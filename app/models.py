"""
models.py
---------
Defines our database tables as Python classes using SQLAlchemy ORM
(Object Relational Mapper). Instead of writing raw SQL like:

    CREATE TABLE employee (id INTEGER PRIMARY KEY, name TEXT, ...)

...we write a Python class, and SQLAlchemy generates the SQL for us.
Each class = one table. Each attribute = one column.
"""

from datetime import date, datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db


class User(UserMixin, db.Model):
    """
    Login account for the portal.
    UserMixin (from flask_login) automatically gives this class the
    methods Flask-Login needs (is_authenticated, is_active, get_id, etc.)

    role: "admin" (full access), "hr_viewer" (read-only access), or
    "employee" (can only view their OWN linked Employee record).
    """
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="hr_viewer")

    # Only set for role == "employee": links this login to the ONE
    # Employee record it's allowed to view. Admin/HR Viewer accounts
    # leave this as None.
    employee_id = db.Column(db.Integer, db.ForeignKey("employee.id"), nullable=True)
    employee = db.relationship("Employee", backref=db.backref("user_account", uselist=False))

    def set_password(self, raw_password):
        # We NEVER store plain-text passwords. This creates a secure hash.
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    @property
    def is_admin(self):
        return self.role == "admin"

    @property
    def is_employee(self):
        return self.role == "employee"


class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

    # This creates a "virtual" attribute: department.employees
    # gives you a list of all Employee rows linked to this department.
    # It doesn't create a column — SQLAlchemy manages it via the
    # foreign key defined on the Employee model below.
    employees = db.relationship("Employee", backref="department", lazy=True)

    def __repr__(self):
        return f"<Department {self.name}>"


class Employee(db.Model):
    # --- Minimum required columns (enforced in the form, nullable=False here) ---
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    designation = db.Column(db.String(100), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("department.id"), nullable=False)
    date_of_joining = db.Column(db.Date, default=date.today, nullable=False)

    # --- Optional columns — a manager can fill these in later ---
    phone = db.Column(db.String(15), nullable=True)
    salary = db.Column(db.Float, nullable=True)
    photo_filename = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), default="Active")  # Active / Inactive

    def __repr__(self):
        return f"<Employee {self.name}>"


class Attendance(db.Model):
    """One row = one employee's attendance status on one date."""
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey("employee.id"), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    status = db.Column(db.String(20), nullable=False, default="Present")  # Present / Absent / Leave

    employee = db.relationship("Employee", backref="attendance_records")

    # An employee can only have ONE attendance record per date.
    __table_args__ = (
        db.UniqueConstraint("employee_id", "date", name="unique_employee_date"),
    )


class ActivityLog(db.Model):
    """Audit trail: who did what, and when."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    username = db.Column(db.String(50), nullable=False)
    action = db.Column(db.String(255), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<ActivityLog {self.username}: {self.action}>"
