from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from database.db import get_db
from routes.auth_routes import doctor_required
from services.queue_service import add_doctor_event, call_next, clear_delays, complete_consultation, get_queue, mark_no_show, start_consultation

doctor_bp = Blueprint("doctor", __name__, url_prefix="/doctor")


@doctor_bp.get("/dashboard")
@doctor_required
def dashboard():
    doctor_id = session["doctor_id"]
    with get_db() as conn:
        doctor = conn.execute(
            """SELECT d.*, dept.name AS department
               FROM doctors d JOIN departments dept ON dept.id=d.department_id
               WHERE d.id=?""",
            (doctor_id,),
        ).fetchone()
        appointments = conn.execute(
            """SELECT t.*, p.name AS patient_name, p.phone, p.age
               FROM tokens t JOIN patients p ON p.id=t.patient_id
               WHERE t.doctor_id=? AND t.appointment_date IS NOT NULL
               ORDER BY t.appointment_date, t.appointment_time""",
            (doctor_id,),
        ).fetchall()
    return render_template(
        "doctor_dashboard.html",
        doctor=doctor,
        queue=get_queue(doctor_id),
        appointments=appointments,
    )


@doctor_bp.post("/action")
@doctor_required
def action():
    doctor_id = session["doctor_id"]
    action_name = request.form.get("action")
    try:
        if action_name == "call_next":
            token = call_next(doctor_id)
            flash("Patient called." if token else "There are no waiting patients.", "success")
        elif action_name in {"start", "complete", "no_show"}:
            token_id = request.form.get("token_id", type=int)
            with get_db() as conn:
                owned = conn.execute("SELECT id FROM tokens WHERE id=? AND doctor_id=?", (token_id, doctor_id)).fetchone()
            if not owned:
                raise ValueError("This appointment is not assigned to you")
            if action_name == "start":
                start_consultation(token_id)
            elif action_name == "complete":
                complete_consultation(token_id, request.form.get("duration", type=float) or 12)
            else:
                mark_no_show(token_id)
        elif action_name == "delay":
            add_doctor_event(doctor_id, request.form["event_type"], request.form.get("minutes", type=int), request.form.get("note", ""))
            flash("Delay or break added.", "warning")
        elif action_name == "clear_delays":
            clear_delays(doctor_id)
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("doctor.dashboard"))
