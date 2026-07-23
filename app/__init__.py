"""
app/__init__.py
----------------
This uses the "Application Factory" pattern — instead of creating the
Flask app as a global variable, we create it INSIDE a function
(create_app). This is the standard professional way to structure
Flask apps because it makes testing and configuration much easier.
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import os

# These are created here but not yet attached to an app.
# They get "linked" to the Flask app inside create_app() below.
db = SQLAlchemy()
login_manager = LoginManager()


def create_app():
    app = Flask(__name__)
    app.config.from_object("app.config.Config")

    # Make sure required folders exist (important on a fresh deploy,
    # where they won't have been created yet).
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Only create the instance/ folder when we're actually using SQLite.
    # A Postgres connection string (postgresql://...) is not a file path,
    # so trying to treat it like one here would break — this check keeps
    # local SQLite and local/live Postgres both working correctly.
    db_uri = app.config["SQLALCHEMY_DATABASE_URI"]
    if db_uri.startswith("sqlite:///"):
        instance_dir = os.path.dirname(db_uri.replace("sqlite:///", ""))
        os.makedirs(instance_dir, exist_ok=True)

    # Attach our extensions to this specific app instance
    db.init_app(app)
    login_manager.init_app(app)

    # If someone tries to access a page that needs login without
    # being logged in, redirect them to the 'auth.login' route.
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access the portal."
    login_manager.login_message_category = "warning"

    # Import models here (not at the top) to avoid circular imports
    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        # Flask-Login calls this to reload a logged-in user from the
        # session on every request.
        return User.query.get(int(user_id))

    # Blueprints = a way to split routes across multiple files
    # instead of dumping everything into one giant file.
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.employees import employees_bp
    from app.routes.departments import departments_bp
    from app.routes.attendance import attendance_bp
    from app.routes.reports import reports_bp
    from app.routes.users import users_bp
    from app.routes.activity import activity_bp
    from app.routes.profile import profile_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(employees_bp)
    app.register_blueprint(departments_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(activity_bp)
    app.register_blueprint(profile_bp)

    return app
