from flask import Blueprint, jsonify, redirect, render_template, request, url_for
from datetime import date, timedelta
from database.db import get_db
from services.notification_service import notification_for
from services.prediction_service import estimate_for_token
from services.queue_service import create_token
from services.triage_service import suggest_department

patient_bp = Blueprint("patient", __name__)


def _doctors():
    with get_db() as conn:
        return conn.execute("""SELECT d.id, d.slug, d.name, d.photo_url, d.experience_years, d.consultation_fee,
            d.average_consult_minutes, dept.name AS department
            FROM doctors d JOIN departments dept ON dept.id = d.department_id WHERE d.is_active = 1 ORDER BY dept.name, d.name""").fetchall()


@patient_bp.get("/")
def home():
    return render_template("index.html", doctors=_doctors())


@patient_bp.get("/doctors")
def doctor_list():
    return render_template("doctor_list.html", doctors=_doctors())


@patient_bp.get("/doctors/<slug>")
def doctor_detail(slug):
    with get_db() as conn:
        doctor = conn.execute(
            """SELECT d.*, dept.name AS department
               FROM doctors d JOIN departments dept ON dept.id=d.department_id
               WHERE d.slug=? AND d.is_active=1""",
            (slug,),
        ).fetchone()
        if not doctor:
            return "Doctor not found", 404
        availability = conn.execute(
            "SELECT * FROM doctor_availability WHERE doctor_id=? AND available_date>=? ORDER BY available_date",
            (doctor["id"], date.today().isoformat()),
        ).fetchall()
    times = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30", "14:00", "14:30", "15:00", "15:30", "16:00", "16:30"]
    return render_template("doctor_detail.html", doctor=doctor, availability=availability, time_slots=times)


@patient_bp.route("/book", methods=["GET", "POST"])
def book_token():
    if request.method == "POST":
        try:
            token_id = create_token(
                request.form["name"], request.form["phone"], request.form.get("age", type=int),
                request.form.get("doctor_id", type=int), request.form["source"], request.form.get("priority", "normal"),
                request.form.get("symptoms", ""), request.form.get("appointment_date", ""), request.form.get("appointment_time", ""),
            )
            return redirect(url_for("patient.status", token_id=token_id))
        except (KeyError, ValueError) as error:
            return render_template("book_token.html", doctors=_doctors(), error=str(error)), 400
    return render_template("book_token.html", doctors=_doctors())


@patient_bp.get("/status/<int:token_id>")
def status(token_id):
    with get_db() as conn:
        token = conn.execute("""SELECT t.*, p.name AS patient_name, d.name AS doctor_name, dept.name AS department
            FROM tokens t JOIN patients p ON p.id = t.patient_id JOIN doctors d ON d.id = t.doctor_id
            JOIN departments dept ON dept.id = d.department_id WHERE t.id = ?""", (token_id,)).fetchone()
    if not token:
        return "Token not found", 404
    return render_template("patient_status.html", token=token, token_id=token_id)


@patient_bp.get("/api/status/<int:token_id>")
def status_api(token_id):
    with get_db() as conn:
        token = conn.execute("SELECT id, token_number, status, no_show_count FROM tokens WHERE id = ?", (token_id,)).fetchone()
    if not token:
        return jsonify({"error": "Token not found"}), 404
    if token["status"] in {"completed", "expired", "cancelled"}:
        message = "Your token has expired after two missed calls." if token["status"] == "expired" else f"Your visit is {token['status']}."
        return jsonify({"status": token["status"], "message": message, "estimate": None})
    estimate = estimate_for_token(token_id)
    return jsonify({"status": token["status"], "message": notification_for(token_id), "estimate": estimate})


@patient_bp.post("/api/triage")
def triage_api():
    return jsonify(suggest_department(request.form.get("symptoms", "")))
