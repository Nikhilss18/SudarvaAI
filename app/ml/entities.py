
import re


ENTITY_PATTERNS = {
    "invoice_number": [
        r"\b(?:invoice|inv)\s*(?:(?:number|no\.?)\s*)?(?:#|:)?\s*(?:is\s*)?([A-Z0-9][A-Z0-9/-]{2,})\b"
    ],

    "order_id": [
        r"\border\s*(?:(?:id|number|no\.?)\s*)?(?:#|:)?\s*(?:is\s*)?([A-Z0-9][A-Z0-9/-]{2,})\b"
    ],

    "payment_reference": [
        r"\b(?:payment|transaction)\s*(?:(?:reference|ref|id|number|no\.?)\s*)?(?:#|:)?\s*(?:is\s*)?([A-Z0-9][A-Z0-9/-]{2,})\b"
    ],

    "date": [
        r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
        r"\b\d{4}-\d{2}-\d{2}\b",
    ],

    "amount": [
        r"(?:₹|INR|Rs\.?)\s?\d+(?:,\d{3})*(?:\.\d{1,2})?",
        r"(?:\$|USD)\s?\d+(?:,\d{3})*(?:\.\d{1,2})?",
        r"(?:€|EUR)\s?\d+(?:,\d{3})*(?:\.\d{1,2})?",
    ]
}


def extract_entities(message):
    """Extract customer-support entities from text."""

    if not isinstance(message, str) or not message.strip():
        return {}

    extracted = {}

    for entity_type, patterns in ENTITY_PATTERNS.items():
        matches = []

        for pattern in patterns:
            results = re.findall(
                pattern,
                message,
                flags=re.IGNORECASE
            )
            matches.extend(results)

        unique_matches = list(dict.fromkeys(matches))

        if unique_matches:
            extracted[entity_type] = unique_matches

    return extracted


if __name__ == "__main__":

    sample_messages = [
        "Please send invoice number INV-98765.",
        "Where is my order ID ORD-12345?",
        "My payment reference is TXN-78901.",
        "I need a refund of ₹2,500.",
        "Please check my order ORD-12345 before 12/12/2026."
    ]

    for message in sample_messages:
        print("\nCustomer:", message)
        print("Extracted entities:", extract_entities(message))
