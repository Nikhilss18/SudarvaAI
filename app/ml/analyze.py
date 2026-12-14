
"""
SUDARVA AI
Customer Ticket Analysis Engine

Combines:
- Intent classification
- Confidence and clarification detection
- Sentiment analysis
- Entity extraction
- Customer context intelligence
- Repeat issue detection
- Priority prediction
- Ticket summarization
- Intelligent suggested responses
"""

from app.ml.predict import predict_intent
from app.ml.sentiment import analyze_sentiment
from app.ml.priority import predict_priority
from app.ml.entities import extract_entities
from app.ml.response import generate_summary, generate_response
from app.database.db import get_customer_context


def analyze_ticket(message):

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Customer message cannot be empty.")

    message = message.strip()

    # 1. Extract customer entities
    entities = extract_entities(message)

    # 2. Retrieve previous tickets matching reference numbers
    customer_context = get_customer_context(entities)

    # 3. Predict customer intent
    intent_result = predict_intent(message)

    # 4. Analyse customer sentiment
    sentiment_result = analyze_sentiment(message)

    # 5. Handle ambiguous requests
    if intent_result.get("clarification_needed", False):

        return {
            **intent_result,
            **sentiment_result,
            "entities": entities,
            "customer_context": customer_context,
            "analysis_status": "needs_clarification",
            "intent_confirmed": False,
            "priority": None,
            "summary": None,
            "suggested_response": None
        }

    # 6. Predict ticket priority
    priority_result = predict_priority(
        message,
        intent_result["predicted_intent"],
        sentiment_result["sentiment"]
    )

    # 7. Generate summary
    summary = generate_summary(
        message,
        intent_result["predicted_intent"],
        sentiment_result["sentiment"],
        priority_result["priority"]
    )

    # 8. Generate suggested response
    suggested_response = generate_response(
        intent_result["predicted_intent"],
        sentiment_result["sentiment"],
        priority_result["priority"],
        entities=entities
    )

    return {
        **intent_result,
        **sentiment_result,
        **priority_result,
        "entities": entities,
        "customer_context": customer_context,
        "analysis_status": "completed",
        "intent_confirmed": True,
        "summary": summary,
        "suggested_response": suggested_response
    }


if __name__ == "__main__":

    test_messages = [
        "My payment was deducted but my order was not confirmed. I am frustrated.",
        "Download my invoice.",
        "Get invoice #37777.",
        "I am happy with your support. Please help me track my order.",
        "Please check order ORD-12345 and invoice INV-98765. I paid ₹2,500."
    ]

    for message in test_messages:

        print("\n" + "=" * 65)
        print("CUSTOMER:", message)
        print("=" * 65)

        result = analyze_ticket(message)

        print("PREDICTED INTENT:", result.get("predicted_intent"))
        print("SENTIMENT:", result.get("sentiment"))
        print("PRIORITY:", result.get("priority"))
        print("EXTRACTED ENTITIES:", result.get("entities"))
        print("CUSTOMER CONTEXT:", result.get("customer_context"))
        print("ANALYSIS STATUS:", result.get("analysis_status"))
