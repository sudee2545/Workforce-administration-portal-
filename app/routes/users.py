"""
routes/users.py
-----------------
Lets an Admin create additional login accounts (e.g. an HR Viewer
account for someone who should only view data, not edit it).
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import User
from app.utils import admin_required, log_activity, validate_password
from app.email_utils import send_welcome_email

users_bp = Blueprint("users", __name__, url_prefix="/users")


@users_bp.route("/")
@login_required
@admin_required
def list_users():
    users = User.query.order_by(User.username).all()
    return render_template("users/list.html", users=users)


@users_bp.route("/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_user():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        role = request.form.get("role", "hr_viewer")

        error = None
        if not username:
            error = "Username is required."
        elif not email:
            error = "Email is required to send login credentials."
        elif User.query.filter_by(username=username).first():
            error = f"Username '{username}' is already taken."
        elif password != confirm_password:
            error = "Passwords do not match."
        else:
            is_valid, password_error = validate_password(password)
            if not is_valid:
                error = password_error

        if error:
            flash(error, "danger")
            return render_template("users/add.html", form_data=request.form)

        new_user = User(username=username, email=email, role=role)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        log_activity(f"Created user '{username}' with role '{role}'")

        role_label = "Admin (full access)" if role == "admin" else "HR Viewer (read-only)"
        login_url = url_for("auth.login", _external=True)
        email_sent, email_error = send_welcome_email(
            to_email=email,
            name=username,
            username=username,
            password=password,
            login_url=login_url,
            role_label=role_label,
        )

        if email_sent:
            flash(f"User '{username}' created, and login credentials were emailed.", "success")
        else:
            flash(
                f"User '{username}' created. Could not email credentials ({email_error}). "
                f"Share manually — Username: {username} / Password: {password}",
                "warning",
            )

        return redirect(url_for("users.list_users"))

    return render_template("users/add.html", form_data={})


@users_bp.route("/<int:user_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_user(user_id):
    if user_id == current_user.id:
        flash("You can't delete your own account while logged in.", "danger")
        return redirect(url_for("users.list_users"))

    user = User.query.get_or_404(user_id)
    username = user.username
    db.session.delete(user)
    db.session.commit()
    log_activity(f"Deleted user '{username}'")
    flash(f"User '{username}' deleted.", "info")
    return redirect(url_for("users.list_users"))
