"""
config.py
---------
All configuration values live here in ONE place.
This is a common real-world pattern: never hardcode settings
(like secret keys or database paths) inside your route files.
"""

import os
from dotenv import load_dotenv

# BASE_DIR = the absolute path of the project's root folder.
# We use this to build reliable file paths regardless of where
# the app is run from.
BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))

# Load variables from a local .env file (if one exists) into the
# environment, so os.environ.get(...) below can see them. This only
# matters for LOCAL development — on Render, there is no .env file;
# environment variables are set directly in the dashboard instead,
# and load_dotenv() simply does nothing if it finds no .env file.
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    # SECRET_KEY is used by Flask to secure sessions/cookies (login state).
    # In a real production app, this would come from an environment
    # variable, never hardcoded. For learning purposes, this is fine.
    SECRET_KEY = os.environ.get("SECRET_KEY", "Workforce-dev-secret-key-change-later")

    # Database: if a DATABASE_URL environment variable is set (e.g. a Neon
    # or Render Postgres connection string), use that — this is how the
    # LIVE deployed app connects to a real, persistent database server.
    # Otherwise, fall back to a local SQLite file — this is what you get
    # automatically when running on your own laptop with no env vars set.
    _database_url = os.environ.get("DATABASE_URL")
    if _database_url:
        # Some providers (Heroku-style) hand out URLs starting with
        # "postgres://", but SQLAlchemy's driver needs "postgresql://".
        if _database_url.startswith("postgres://"):
            _database_url = _database_url.replace("postgres://", "postgresql://", 1)
        SQLALCHEMY_DATABASE_URI = _database_url
    else:
        SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "instance", "Workforce.db")

    # Disables a feature we don't need; avoids a console warning.
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    COMPANY_NAME = "Workforce administration portal "

    # Where employee photo uploads get stored
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "app", "static", "uploads", "employee_photos")
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024  # 2 MB max upload size
