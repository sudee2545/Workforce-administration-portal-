"""
utils.py
--------
Shared helper functions used across multiple route files.
Keeping these in one place avoids duplicating logic (DRY principle).
"""

import re
import secrets
import string
from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user
from app import db
from app.models import ActivityLog


def admin_required(view_func):
    """
    A custom decorator (like @login_required, but stricter).
    Blocks access unless the logged-in user has role == 'admin'.
    HR Viewers get redirected with a friendly message instead of an
    error page.

    Usage:
        @employees_bp.route("/add")
        @login_required
        @admin_required
        def add_employee():
            ...
    """
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("You don't have permission to do that. Contact an admin.", "danger")
            return redirect(url_for("dashboard.index"))
        return view_func(*args, **kwargs)
    return wrapped


def staff_required(view_func):
    """
    Blocks access for the 'employee' role. Use this on any page meant
    for Admin/HR Viewer only (employee lists, reports, attendance
    marking, etc.) — an Employee login should only ever see their own
    profile via the 'profile' blueprint, nothing else in the system.
    """
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated or current_user.is_employee:
            flash("You don't have permission to view that page.", "danger")
            return redirect(url_for("profile.index"))
        return view_func(*args, **kwargs)
    return wrapped


def generate_temp_password(length=10):
    """
    Generates a random password that satisfies validate_password()'s
    rules (length, uppercase, digit) — used when auto-creating a login
    for a new employee, so we always start from a compliant password.
    """
    alphabet = string.ascii_letters + string.digits
    while True:
        password = "".join(secrets.choice(alphabet) for _ in range(length))
        if any(c.isupper() for c in password) and any(c.isdigit() for c in password):
            return password


def log_activity(action):
    """
    Records an entry in the activity log, e.g:
        log_activity(f"Added employee '{employee.name}'")

    Called AFTER a db.session.commit() for the actual change, then
    commits again for the log entry itself.
    """
    entry = ActivityLog(
        user_id=current_user.id if current_user.is_authenticated else None,
        username=current_user.username if current_user.is_authenticated else "system",
        action=action,
    )
    db.session.add(entry)
    db.session.commit()


def validate_password(password):
    """
    Enforces a minimum password strength.
    Returns (is_valid: bool, error_message: str or None)

    Rules: at least 8 characters, one uppercase letter, one digit.
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r"[0-9]", password):
        return False, "Password must contain at least one number."
    return True, None


ALLOWED_PHOTO_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}


def allowed_photo(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_PHOTO_EXTENSIONS
