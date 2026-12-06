from datetime import datetime
from database.db import get_db

PRIORITY_RANK = {"emergency": 1, "senior": 2, "follow-up": 3, "normal": 4}
VALID_PRIORITIES = set(PRIORITY_RANK)


def _token_number(doctor_id, count):
    return f"D{doctor_id}-{count:03d}"


def create_token(name, phone, age, doctor_id, source, priority="normal", symptoms="", appointment_date="", appointment_time=""):
    if priority not in VALID_PRIORITIES or source not in {"online", "walk-in"}:
        raise ValueError("Invalid priority or token source")
    name = (name or "").strip()
    phone = (phone or "").strip()
    if not name or not phone:
        raise ValueError("Name and phone number are required")
    if age is not None and not 0 <= int(age) <= 130:
        raise ValueError("Age must be between 0 and 130")
    with get_db() as conn:
        doctor = conn.execute("SELECT id FROM doctors WHERE id = ? AND is_active = 1", (doctor_id,)).fetchone()
        if not doctor:
            raise ValueError("Selected doctor is unavailable")
        if appointment_date and appointment_time:
            available = conn.execute(
                "SELECT id FROM doctor_availability WHERE doctor_id=? AND available_date=?",
                (doctor_id, appointment_date),
            ).fetchone()
            if not available:
                raise ValueError("The selected date is not available")
            booked = conn.execute(
                """SELECT id FROM tokens
                   WHERE doctor_id=? AND appointment_date=? AND appointment_time=? AND status NOT IN ('cancelled','expired','completed')""",
                (doctor_id, appointment_date, appointment_time),
            ).fetchone()
            if booked:
                raise ValueError("This time slot is already booked")
        cur = conn.execute("INSERT INTO patients(name, phone, age) VALUES (?, ?, ?)", (name, phone, age))
        patient_id = cur.lastrowid
        sequence = conn.execute("SELECT COUNT(*) AS total FROM tokens WHERE doctor_id = ?", (doctor_id,)).fetchone()["total"] + 1
        max_order = conn.execute("SELECT COALESCE(MAX(queue_order), 0) AS max_order FROM tokens WHERE doctor_id = ?", (doctor_id,)).fetchone()["max_order"]
        # Higher clinical priority joins ahead of lower priority patients, preserving order within a priority.
        before = conn.execute(
            """SELECT MIN(queue_order) AS first_order FROM tokens
               WHERE doctor_id = ? AND status IN ('waiting', 'called')
                 AND CASE priority WHEN 'emergency' THEN 1 WHEN 'senior' THEN 2 WHEN 'follow-up' THEN 3 ELSE 4 END > ?""",
            (doctor_id, PRIORITY_RANK[priority]),
        ).fetchone()["first_order"]
        queue_order = before if before is not None else max_order + 1
        if before is not None:
            conn.execute("UPDATE tokens SET queue_order = queue_order + 1 WHERE doctor_id = ? AND queue_order >= ?", (doctor_id, queue_order))
        cur = conn.execute(
            """INSERT INTO tokens(token_number, patient_id, doctor_id, source, priority, queue_order, symptoms, appointment_date, appointment_time)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (_token_number(doctor_id, sequence), patient_id, doctor_id, source, priority, queue_order, symptoms.strip(), appointment_date or None, appointment_time or None),
        )
        return cur.lastrowid


def get_queue(doctor_id):
    with get_db() as conn:
        return conn.execute(
            """SELECT t.*, p.name AS patient_name, p.age, d.name AS doctor_name
               FROM tokens t JOIN patients p ON p.id = t.patient_id JOIN doctors d ON d.id = t.doctor_id
               WHERE t.doctor_id = ? AND t.status IN ('waiting', 'called', 'in_consultation')
               ORDER BY t.queue_order""", (doctor_id,)
        ).fetchall()


def call_next(doctor_id):
    with get_db() as conn:
        current = conn.execute("SELECT id FROM tokens WHERE doctor_id = ? AND status = 'in_consultation'", (doctor_id,)).fetchone()
        if current:
            raise ValueError("Complete the current consultation before calling another patient")
        token = conn.execute("SELECT id FROM tokens WHERE doctor_id = ? AND status = 'waiting' ORDER BY queue_order LIMIT 1", (doctor_id,)).fetchone()
        if not token:
            return None
        conn.execute("UPDATE tokens SET status = 'called', called_at = ? WHERE id = ?", (datetime.now().isoformat(timespec="seconds"), token["id"]))
        return token["id"]


def start_consultation(token_id):
    with get_db() as conn:
        conn.execute("UPDATE tokens SET status = 'in_consultation' WHERE id = ? AND status = 'called'", (token_id,))


def complete_consultation(token_id, duration_minutes):
    if duration_minutes <= 0:
        raise ValueError("Consultation duration must be positive")
    with get_db() as conn:
        token = conn.execute("SELECT doctor_id FROM tokens WHERE id = ? AND status IN ('called', 'in_consultation')", (token_id,)).fetchone()
        if not token:
            raise ValueError("Token cannot be completed")
        timestamp = datetime.now().isoformat(timespec="seconds")
        conn.execute("UPDATE tokens SET status = 'completed', completed_at = ? WHERE id = ?", (timestamp, token_id))
        conn.execute("INSERT INTO consult_logs(token_id, doctor_id, duration_minutes, completed_at) VALUES (?, ?, ?, ?)", (token_id, token["doctor_id"], duration_minutes, timestamp))


def mark_no_show(token_id):
    with get_db() as conn:
        token = conn.execute("SELECT doctor_id, no_show_count FROM tokens WHERE id = ? AND status = 'called'", (token_id,)).fetchone()
        if not token:
            raise ValueError("Only a called token can be marked no-show")
        misses = token["no_show_count"] + 1
        if misses >= 2:
            conn.execute("UPDATE tokens SET status = 'expired', no_show_count = ? WHERE id = ?", (misses, token_id))
            return "expired"
        last = conn.execute("SELECT COALESCE(MAX(queue_order), 0) AS last_order FROM tokens WHERE doctor_id = ?", (token["doctor_id"],)).fetchone()["last_order"]
        conn.execute("UPDATE tokens SET status = 'waiting', no_show_count = ?, queue_order = ? WHERE id = ?", (misses, last + 1, token_id))
        return "moved_back"


def add_doctor_event(doctor_id, event_type, minutes, note=""):
    if event_type not in {"delay", "break"} or int(minutes) <= 0:
        raise ValueError("Provide a valid event and duration")
    with get_db() as conn:
        conn.execute("INSERT INTO doctor_events(doctor_id, event_type, minutes, note) VALUES (?, ?, ?, ?)", (doctor_id, event_type, int(minutes), note.strip()))


def clear_delays(doctor_id):
    with get_db() as conn:
        conn.execute("UPDATE doctor_events SET is_active = 0 WHERE doctor_id = ? AND is_active = 1", (doctor_id,))
