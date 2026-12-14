
import pytest

from app.ml.predict import predict_intent
from app.ml.sentiment import analyze_sentiment
from app.ml.priority import predict_priority
from app.ml.analyze import analyze_ticket


def test_payment_intent():
    result = predict_intent(
        "My payment was deducted but my order was not confirmed."
    )
    assert result["predicted_intent"] == "payment_issue"


def test_negative_sentiment():
    result = analyze_sentiment(
        "This is terrible. I am very disappointed."
    )
    assert result["sentiment"] == "negative"


def test_high_priority():
    result = predict_priority(
        "My money was deducted and I need help immediately.",
        "payment_issue",
        "negative"
    )
    assert result["priority"] == "high"


def test_complete_ticket_analysis():
    result = analyze_ticket(
        "My payment was deducted but my order was not confirmed."
    )

    assert "predicted_intent" in result
    assert "sentiment" in result
    assert "priority" in result
    assert "summary" in result
    assert "suggested_response" in result


def test_empty_message():
    with pytest.raises(ValueError):
        analyze_ticket("")
