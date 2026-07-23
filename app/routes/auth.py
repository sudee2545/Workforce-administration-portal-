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

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        # .strip() removes accidental leading/trailing spaces or
        # newlines that sneak in from copy-pasting credentials out of
        # an email — a very common real-world cause of "works when I
        # type it, fails when I paste it".
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        # Case-insensitive username match. Employee usernames are
        # email addresses, and people aren't always consistent about
        # case when typing them back in — this avoids "invalid
        # credentials" purely because of Test@Saloc.in vs test@saloc.in.
        user = User.query.filter(User.username.ilike(username)).first()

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