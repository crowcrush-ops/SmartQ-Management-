from functools import wraps
from urllib.parse import urlparse

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from database.db import get_db

auth_bp = Blueprint("auth", __name__)


def _is_safe_local_url(url):
    return bool(url) and urlparse(url).scheme == "" and urlparse(url).netloc == "" and url.startswith("/")


def staff_required(view):
    """Allow the receptionist and administrator to use queue operations."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if session.get("role") not in {"receptionist", "admin"}:
            flash("Please sign in as reception staff or an administrator.", "error")
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    """Restrict clinic analytics to the administrator."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Administrator sign-in is required for analytics.", "error")
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        return view(*args, **kwargs)
    return wrapped


def doctor_required(view):
    """Restrict a doctor's dashboard to that doctor's account."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if session.get("role") != "doctor":
            flash("Doctor sign-in is required.", "error")
            return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
        return view(*args, **kwargs)
    return wrapped


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    next_url = request.values.get("next", "")
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if username == current_app.config["ADMIN_USERNAME"] and password == current_app.config["ADMIN_PASSWORD"]:
            session.clear()
            session["role"] = "admin"
            session["username"] = username
            destination = next_url if _is_safe_local_url(next_url) else url_for("admin.dashboard")
            return redirect(destination)
        if username == current_app.config["RECEPTIONIST_USERNAME"] and password == current_app.config["RECEPTIONIST_PASSWORD"]:
            session.clear()
            session["role"] = "receptionist"
            session["username"] = username
            destination = next_url if _is_safe_local_url(next_url) else url_for("staff.dashboard")
            return redirect(destination)
        with get_db() as conn:
            doctor = conn.execute(
                "SELECT id, name FROM doctors WHERE username=? AND password=? AND is_active=1",
                (username, password),
            ).fetchone()
        if doctor:
            session.clear()
            session["role"] = "doctor"
            session["username"] = username
            session["doctor_id"] = doctor["id"]
            destination = next_url if _is_safe_local_url(next_url) else url_for("doctor.dashboard")
            return redirect(destination)
        flash("Incorrect username or password.", "error")
    return render_template("login.html", next_url=next_url)


@auth_bp.post("/logout")
def logout():
    session.clear()
    flash("You have signed out.", "success")
    return redirect(url_for("patient.home"))
