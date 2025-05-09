import os

from flask import Blueprint, render_template
from flask_login import login_required

from config import role_required

security_bp = Blueprint("security", __name__, template_folder="templates")


@security_bp.route("/security", methods=["GET"])
@login_required
@role_required("sec_admin")  # Only users with 'sec_admin' role can access
def security_dashboard() -> str:
    """renders security page which displays previous 100 security logs to prevent malicious attacks"""
    log_file_path = os.path.join(os.getcwd(), "security.log")
    log_entries = []

    try:
        with open(log_file_path, "r") as f:
            lines = f.readlines()
            log_entries = lines[-100:]  # Get the last 100 entries
            log_entries.reverse()  # Newest first
    except FileNotFoundError:
        pass  # If log file doesn't exist yet, just show an empty list

    return render_template("security/security.html", log_entries=log_entries)
