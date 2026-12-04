from flask import Blueprint, flash, redirect, render_template, request, url_for
from database.db import get_db
from routes.auth_routes import staff_required
from services.queue_service import add_doctor_event, call_next, clear_delays, complete_consultation, get_queue, mark_no_show, start_consultation

staff_bp = Blueprint("staff", __name__, url_prefix="/staff")


def _doctors():
    with get_db() as conn:
        return conn.execute("SELECT d.id, d.name, dept.name AS department FROM doctors d JOIN departments dept ON dept.id = d.department_id WHERE d.is_active = 1").fetchall()


@staff_bp.get("/")
@staff_required
def dashboard():
    doctors = _doctors()
    doctor_id = request.args.get("doctor_id", type=int) or (doctors[0]["id"] if doctors else None)
    return render_template("staff_dashboard.html", doctors=doctors, selected_doctor=doctor_id, queue=get_queue(doctor_id) if doctor_id else [])


@staff_bp.post("/action")
@staff_required
def action():
    doctor_id = request.form.get("doctor_id", type=int)
    action_name = request.form.get("action")
    try:
        if action_name == "call_next":
            token = call_next(doctor_id)
            flash("Patient called." if token else "There are no waiting patients.", "success")
        elif action_name == "start":
            start_consultation(request.form.get("token_id", type=int))
            flash("Consultation started.", "success")
        elif action_name == "complete":
            complete_consultation(request.form.get("token_id", type=int), request.form.get("duration", type=float) or 12)
            flash("Consultation completed; predictions have been refreshed.", "success")
        elif action_name == "no_show":
            result = mark_no_show(request.form.get("token_id", type=int))
            flash("Token expired after second missed call." if result == "expired" else "Patient moved to the back of the queue.", "warning")
        elif action_name == "delay":
            add_doctor_event(doctor_id, request.form["event_type"], request.form.get("minutes", type=int), request.form.get("note", ""))
            flash("Delay added; every pending ETA was shifted.", "warning")
        elif action_name == "clear_delays":
            clear_delays(doctor_id)
            flash("Active delays cleared.", "success")
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("staff.dashboard", doctor_id=doctor_id))
