from services.prediction_service import estimate_for_token


def notification_for(token_id):
    estimate = estimate_for_token(token_id)
    if not estimate:
        return None
    if estimate["people_ahead"] == 0:
        return "It is your turn now — please come to the consultation room."
    if estimate["wait_minutes"] <= 15:
        return "Your turn is near, please come now."
    return "You are in the queue. We will let you know when your turn is near."
