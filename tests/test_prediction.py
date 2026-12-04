from services.prediction_service import estimate_for_token
from services.queue_service import add_doctor_event, create_token


def test_doctor_delay_shifts_estimate():
    first = create_token("First", "100", 30, 1, "online")
    second = create_token("Second", "101", 30, 1, "online")
    before = estimate_for_token(second)
    add_doctor_event(1, "break", 15, "Lunch")
    after = estimate_for_token(second)
    assert before["people_ahead"] == 1
    assert after["delay_minutes"] == 15
    assert after["wait_minutes"] >= before["wait_minutes"] + 15
