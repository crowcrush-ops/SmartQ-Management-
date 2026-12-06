from database.db import get_db
from services.queue_service import call_next, create_token, mark_no_show
from datetime import date


def test_priority_order_and_no_show_rules():
    normal = create_token("Normal", "100", 30, 1, "online", "normal")
    emergency = create_token("Emergency", "101", 30, 1, "walk-in", "emergency")
    assert call_next(1) == emergency
    assert mark_no_show(emergency) == "moved_back"
    assert call_next(1) == normal
    # Call the emergency token a second time and expire it.
    assert call_next(1) == emergency
    assert mark_no_show(emergency) == "expired"
    with get_db() as conn:
        status = conn.execute("SELECT status FROM tokens WHERE id = ?", (emergency,)).fetchone()["status"]
    assert status == "expired"


def test_scheduled_appointment_slot_cannot_be_double_booked():
    availability = date.today().isoformat()
    create_token("Prakash", "100", 30, 1, "online", appointment_date=availability, appointment_time="10:30")
    try:
        create_token("Second Patient", "101", 30, 1, "online", appointment_date=availability, appointment_time="10:30")
        assert False, "The same doctor/date/time slot should not accept a second appointment"
    except ValueError as error:
        assert "already booked" in str(error)
