"""
routes/auth.py
---------------
Handles admin login and logout for the portal.

A Blueprint is Flask's way of grouping related routes together so
you don't have to put every @app.route in one massive file.
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required
from app.models import User

# 'auth' is the name we use elsewhere to refer to this blueprint,
# e.g. url_for('auth.login')
auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            flash(f"Welcome back, {username}!", "success")

            # Employee-role logins never see the staff dashboard —
            # send them straight to their own profile page instead.
            if user.is_employee:
                return redirect(url_for("profile.index"))

            # If the user was redirected here from a protected page,
            # send them back to where they originally wanted to go.
            next_page = request.args.get("next")
            return redirect(next_page or url_for("dashboard.index"))
        else:
            flash("Invalid username or password.", "danger")

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
