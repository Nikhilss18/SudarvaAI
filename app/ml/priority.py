
def predict_priority(message, intent, sentiment):
    text = message.lower()

    urgent_words = [
        "urgent", "immediately", "asap",
        "cannot access", "fraud", "unauthorized",
        "charged twice", "money deducted"
    ]

    high_priority_intents = [
        "payment_issue",
        "account_security",
        "fraud",
        "cash_withdrawal"
    ]

    if (
        any(word in text for word in urgent_words)
        or intent in high_priority_intents
    ):
        priority = "high"

    elif sentiment == "negative":
        priority = "medium"

    else:
        priority = "low"

    return {
        "priority": priority,
        "priority_method": "rule_based"
    }
