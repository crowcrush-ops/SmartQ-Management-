from database.db import get_db, init_db
from datetime import date, timedelta


def seed_data():
    init_db()
    with get_db() as conn:
        if conn.execute("SELECT 1 FROM doctors LIMIT 1").fetchone():
            profiles = {
                "Dr. Asha Menon": ("asha-menon", "https://images.unsplash.com/photo-1559839734-2b71ea197ec2?w=500", 12, 600, "dr.asha", "doctor123"),
                "Dr. Vikram Shah": ("vikram-shah", "https://images.unsplash.com/photo-1612349317150-e413f6a5b16d?w=500", 16, 900, "dr.vikram", "doctor123"),
                "Dr. Neha Iyer": ("neha-iyer", "https://images.unsplash.com/photo-1594824476967-48c8b964273f?w=500", 14, 800, "dr.neha", "doctor123"),
                "Dr. Rohan Das": ("rohan-das", "https://images.unsplash.com/photo-1537368910025-700350fe46c7?w=500", 11, 700, "dr.rohan", "doctor123"),
                "Dr. Priya Nair": ("priya-nair", "https://images.unsplash.com/photo-1584982751601-97dcc096659c?w=500", 13, 650, "dr.priya", "doctor123"),
            }
            for name, profile in profiles.items():
                conn.execute(
                    """UPDATE doctors SET slug=?, photo_url=?, experience_years=?, consultation_fee=?, username=?, password=COALESCE(NULLIF(password,''), ?)
                       WHERE name=?""",
                    (*profile[0:6], name),
                )
            today = date.today()
            for doctor in conn.execute("SELECT id FROM doctors").fetchall():
                conn.execute("DELETE FROM doctor_availability WHERE doctor_id=?", (doctor["id"],))
                for offset in range(7):
                    day = today + timedelta(days=offset)
                    conn.execute(
                        "INSERT INTO doctor_availability(doctor_id, available_date, start_time, end_time) VALUES (?, ?, '09:00', '17:00')",
                        (doctor["id"], day.isoformat()),
                    )
            return
        departments = [
            ("General Medicine", "Fever, cough, fatigue and general health"),
            ("Cardiology", "Heart, chest pain and blood pressure care"),
            ("Orthopedics", "Bones, joints and sports injuries"),
            ("Dermatology", "Skin, hair and allergy care"),
            ("Pediatrics", "Healthcare for children"),
        ]
        conn.executemany("INSERT INTO departments(name, description) VALUES (?, ?)", departments)
        rows = conn.execute("SELECT id, name FROM departments").fetchall()
        department_ids = {row["name"]: row["id"] for row in rows}
        doctors = [
            ("Dr. Asha Menon", department_ids["General Medicine"], 10),
            ("Dr. Vikram Shah", department_ids["Cardiology"], 16),
            ("Dr. Neha Iyer", department_ids["Orthopedics"], 14),
            ("Dr. Rohan Das", department_ids["Dermatology"], 11),
            ("Dr. Priya Nair", department_ids["Pediatrics"], 13),
        ]
        conn.executemany("INSERT INTO doctors(name, department_id, average_consult_minutes) VALUES (?, ?, ?)", doctors)
        profiles = {
            "Dr. Asha Menon": ("asha-menon", "https://images.unsplash.com/photo-1559839734-2b71ea197ec2?w=500", 12, 600, "dr.asha", "doctor123"),
            "Dr. Vikram Shah": ("vikram-shah", "https://images.unsplash.com/photo-1612349317150-e413f6a5b16d?w=500", 16, 900, "dr.vikram", "doctor123"),
            "Dr. Neha Iyer": ("neha-iyer", "https://images.unsplash.com/photo-1594824476967-48c8b964273f?w=500", 14, 800, "dr.neha", "doctor123"),
            "Dr. Rohan Das": ("rohan-das", "https://images.unsplash.com/photo-1537368910025-700350fe46c7?w=500", 11, 700, "dr.rohan", "doctor123"),
            "Dr. Priya Nair": ("priya-nair", "https://images.unsplash.com/photo-1584982751601-97dcc096659c?w=500", 13, 650, "dr.priya", "doctor123"),
        }
        for name, profile in profiles.items():
            conn.execute(
                """UPDATE doctors SET slug=?, photo_url=?, experience_years=?, consultation_fee=?, username=?, password=?
                   WHERE name=?""",
                (*profile, name),
            )
        today = date.today()
        for doctor in conn.execute("SELECT id FROM doctors").fetchall():
            conn.execute("DELETE FROM doctor_availability WHERE doctor_id=?", (doctor["id"],))
            for offset in range(7):
                day = today + timedelta(days=offset)
                conn.execute(
                    "INSERT INTO doctor_availability(doctor_id, available_date, start_time, end_time) VALUES (?, ?, '09:00', '17:00')",
                    (doctor["id"], day.isoformat()),
                )


if __name__ == "__main__":
    seed_data()
