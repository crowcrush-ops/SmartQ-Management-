from database.db import get_db


def dashboard_metrics():
    with get_db() as conn:
        summary = conn.execute("""SELECT
            (SELECT COUNT(*) FROM tokens WHERE status IN ('waiting', 'called', 'in_consultation')) AS waiting,
            (SELECT COUNT(*) FROM tokens WHERE date(created_at) = date('now')) AS today,
            (SELECT ROUND(AVG(duration_minutes), 1) FROM consult_logs) AS average_wait,
            (SELECT COUNT(*) FROM tokens WHERE status = 'expired') AS no_shows""").fetchone()
        doctor_load = conn.execute("""SELECT d.name, COUNT(t.id) AS count FROM doctors d
            LEFT JOIN tokens t ON t.doctor_id = d.id AND t.status IN ('waiting', 'called', 'in_consultation')
            GROUP BY d.id ORDER BY count DESC""").fetchall()
        heatmap = conn.execute("""SELECT strftime('%w', created_at) AS day, strftime('%H', created_at) AS hour, COUNT(*) AS count
            FROM tokens GROUP BY day, hour""").fetchall()
    return {"summary": dict(summary), "doctor_load": [dict(x) for x in doctor_load], "heatmap": [dict(x) for x in heatmap]}
