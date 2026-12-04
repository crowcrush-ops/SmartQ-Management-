from database.db import get_db, init_db


def seed_data():
    init_db()
    with get_db() as conn:
        if conn.execute("SELECT 1 FROM doctors LIMIT 1").fetchone():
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


if __name__ == "__main__":
    seed_data()
