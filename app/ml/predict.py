
import joblib
import pandas as pd
import numpy as np

from pathlib import Path
from collections import Counter
from sklearn.calibration import CalibratedClassifierCV

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = BASE_DIR / "models" / "intent_classifier.joblib"
DATA_PATH = BASE_DIR / "data" / "customer_support.csv"

# Load trained model
model = joblib.load(MODEL_PATH)

# Build intent-to-category mapping
df = pd.read_csv(DATA_PATH)

intent_category = {}

for intent, group in df.groupby("intent"):
    categories = group["category"].dropna()

    if not categories.empty:
        intent_category[intent] = Counter(
            categories
        ).most_common(1)[0][0]


def predict_intent(message):

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Customer message cannot be empty.")

    predicted_intent = model.predict([message])[0]

    category = intent_category.get(
        predicted_intent,
        "Unknown"
    )

    classifier = model.named_steps["classifier"]

    # Calculate probabilities
    if hasattr(model, "predict_proba"):

        probabilities = model.predict_proba([message])[0]
        classes = model.classes_

        sorted_indices = np.argsort(probabilities)[::-1]

        confidence = float(probabilities[sorted_indices[0]])

        probability_gap = (
            float(
                probabilities[sorted_indices[0]]
                - probabilities[sorted_indices[1]]
            )
            if len(sorted_indices) > 1
            else confidence
        )

        confidence_method = "calibrated_probability"

    else:
        probabilities = None
        classes = model.classes_

        confidence = None
        probability_gap = None

        confidence_method = "not_available"

    # Invoice ambiguity detection
    clarification_needed = False
    clarification_question = None

    if probabilities is not None:

        probability_map = dict(zip(classes, probabilities))

        get_invoice_probability = probability_map.get(
            "get_invoice", 0.0
        )

        check_invoice_probability = probability_map.get(
            "check_invoice", 0.0
        )

        invoice_gap = abs(
            get_invoice_probability - check_invoice_probability
        )

        # Initial conservative rule for invoice requests
        if (
            predicted_intent in ["get_invoice", "check_invoice"]
            and invoice_gap < 0.12
        ):

            clarification_needed = True

            clarification_question = (
                "Would you like to view your existing invoice "
                "or download a copy?"
            )

    if isinstance(classifier, CalibratedClassifierCV):
        model_name = "Calibrated Linear SVM"
    else:
        model_name = type(classifier).__name__

    return {
        "customer_message": message,
        "predicted_intent": predicted_intent,
        "category": category,
        "model": model_name,
        "confidence": round(confidence, 4) if confidence is not None else None,
        "probability_gap": round(probability_gap, 4) if probability_gap is not None else None,
        "confidence_method": confidence_method,
        "clarification_needed": clarification_needed,
        "clarification_question": clarification_question
    }


if __name__ == "__main__":

    test_messages = [
        "Where is my order? It has not arrived.",
        "I want to cancel my order.",
        "I forgot my password and cannot log in.",
        "How can I get a refund?",
        "I want to speak with a human agent.",
        "I need my invoice.",
        "Download my invoice.",
        "Show me my existing invoice."
    ]

    for message in test_messages:

        result = predict_intent(message)

        print("\nCustomer:", result["customer_message"])
        print("Intent:", result["predicted_intent"])
        print("Category:", result["category"])
        print("Model:", result["model"])
        print("Confidence:", result["confidence"])
        print("Probability gap:", result["probability_gap"])
        print("Clarification needed:", result["clarification_needed"])
        print("Clarification question:", result["clarification_question"])
