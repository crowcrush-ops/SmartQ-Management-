from datetime import datetime, timedelta
from pathlib import Path
import pickle
from database.db import get_db


def _model_prediction(people_ahead, doctor_average, delay):
    """Optional regression refinement; the transparent rolling average stays the reliable fallback."""
    try:
        model_path = Path(__file__).resolve().parents[2] / "ml" / "model.pkl"
        with model_path.open("rb") as file:
            artifact = pickle.load(file)
        # Named columns keep the live prediction aligned with the model's
        # training features and avoid sklearn's feature-name warning.
        import pandas as pd
        features = artifact.get("features", ["people_ahead", "doctor_average", "delay_minutes"])
        values = [[people_ahead, doctor_average, delay]]
        return float(artifact["model"].predict(pd.DataFrame(values, columns=features))[0])
    except Exception:
        return None


def doctor_average_minutes(doctor_id):
    """Use recent actual consultations when available, else doctor's configured average."""
    with get_db() as conn:
        row = conn.execute(
            """SELECT COALESCE(AVG(duration_minutes),
                        (SELECT average_consult_minutes FROM doctors WHERE id = ?)) AS avg_minutes
               FROM (SELECT duration_minutes FROM consult_logs WHERE doctor_id = ?
                     ORDER BY completed_at DESC LIMIT 20)""",
            (doctor_id, doctor_id),
        ).fetchone()
    return round(float(row["avg_minutes"] or 12), 1)


def active_delay_minutes(doctor_id):
    with get_db() as conn:
        row = conn.execute(
            "SELECT COALESCE(SUM(minutes), 0) AS minutes FROM doctor_events WHERE doctor_id = ? AND is_active = 1",
            (doctor_id,),
        ).fetchone()
    return int(row["minutes"])


def estimate_for_token(token_id):
    with get_db() as conn:
        token = conn.execute("SELECT * FROM tokens WHERE id = ?", (token_id,)).fetchone()
        if not token:
            return None
        ahead = conn.execute(
            """SELECT COUNT(*) AS total FROM tokens
               WHERE doctor_id = ? AND status IN ('waiting', 'called', 'in_consultation')
                 AND queue_order < ?""",
            (token["doctor_id"], token["queue_order"]),
        ).fetchone()["total"]
    average = doctor_average_minutes(token["doctor_id"])
    delay = active_delay_minutes(token["doctor_id"])
    baseline = ahead * average + delay
    regression = _model_prediction(ahead, average, delay)
    # Do not let an untrained/synthetic model override the live observed estimate by much.
    wait_minutes = int(round(regression)) if regression is not None and abs(regression - baseline) <= max(8, baseline * .25) else int(round(baseline))
    eta = datetime.now() + timedelta(minutes=wait_minutes)
    arrival_time = eta.strftime("%I:%M %p").lstrip("0")
    return {"people_ahead": ahead, "average_minutes": average, "delay_minutes": delay,
            "wait_minutes": wait_minutes, "arrival_time": arrival_time}
