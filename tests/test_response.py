
"""
SUDARVA AI
Response Quality Test Suite v1

Tests:
- Intent-specific responses
- Sentiment-aware responses
- Priority-aware responses
- Unknown intent fallback
"""

from app.ml.response import generate_response


def test_invoice_response():
    response = generate_response("get_invoice", "positive", "low")

    assert "invoice" in response.lower()
    assert "order id" in response.lower()


def test_payment_response():
    response = generate_response("payment_issue", "positive", "medium")

    assert "payment" in response.lower()
    assert "transaction reference" in response.lower()


def test_negative_sentiment_apology():
    response = generate_response("get_invoice", "negative", "medium")

    assert "apologize" in response.lower()
    assert "invoice" in response.lower()


def test_positive_sentiment_greeting():
    response = generate_response("get_invoice", "positive", "low")

    assert "thank you" in response.lower()


def test_high_priority_response():
    response = generate_response("payment_issue", "positive", "high")

    assert "high priority" in response.lower()
    assert "promptly" in response.lower()


def test_unknown_intent_fallback():
    response = generate_response("unknown_intent", "neutral", "low")

    assert "more details" in response.lower()
    assert "support team" in response.lower()
