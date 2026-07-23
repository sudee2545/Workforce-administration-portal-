"""
routes/activity.py
--------------------
Read-only audit trail page — shows who did what, and when.
"""

from flask import Blueprint, render_template, request
from flask_login import login_required
from app.models import ActivityLog
from app.utils import staff_required

activity_bp = Blueprint("activity", __name__, url_prefix="/activity")


@activity_bp.route("/")
@login_required
@staff_required
def list_activity():
    page = request.args.get("page", 1, type=int)
    pagination = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    return render_template("activity/list.html", pagination=pagination)
