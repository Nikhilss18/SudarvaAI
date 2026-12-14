
"""
SUDARVA AI
AI-Powered Customer Intelligence Platform

Model training pipeline:
1. Load and validate customer support data.
2. Prepare custom TF-IDF stop words.
3. Split data into training, validation and test sets.
4. Train and compare three classifiers.
5. Select the best model using validation macro F1.
6. Retrain the selected model on training + validation data.
7. Evaluate on the held-out test set.
8. Save the model and evaluation reports.
"""

import joblib
import pandas as pd

from pathlib import Path

from sklearn.model_selection import train_test_split

from sklearn.feature_extraction.text import (
    TfidfVectorizer,
    ENGLISH_STOP_WORDS
)

from sklearn.pipeline import Pipeline

from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "data" / "customer_support.csv"

MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "intent_classifier.joblib"

REPORT_DIR = BASE_DIR / "reports"


# ============================================================
# 2. CUSTOM TF-IDF STOP WORDS
# ============================================================

# Important customer-support vocabulary that must be retained.
# Some of these words are absent from the current dataset.
# Preserving them does not create training examples for them.

DOMAIN_WORDS = {
    # Invoice-related vocabulary
    "bill",
    "invoice",
    "show",
    "find",
    "get",
    "locate",
    "check",
    "download",
    "send",
    "receive",
    "mail",
    "email",
    "copy",
    "view",
    "existing",
    "verify",

    # Customer-support vocabulary
    "order",
    "track",
    "tracking",
    "refund",
    "payment",
    "account",
    "password",
    "cancel",
    "return",
    "delivery",
    "shipment",
    "subscription",
    "customer",
    "support",
    "help",
    "service",

    # Negation-related vocabulary
    "no",
    "not",
    "never",
    "none",
    "neither",
    "nor",
    "nothing",
    "without"
}


# Remove domain-specific words from the standard stop-word list.
# This allows TF-IDF to retain them.

CUSTOM_STOP_WORDS = sorted(
    set(ENGLISH_STOP_WORDS) - DOMAIN_WORDS
)


# ============================================================
# 3. MODEL DEFINITIONS
# ============================================================

def create_models():

    return {
        "Logistic Regression": LogisticRegression(
            max_iter=1500,
            class_weight="balanced"
        ),

        "Multinomial Naive Bayes": MultinomialNB(),

        "Calibrated Linear SVM": CalibratedClassifierCV(
            estimator=LinearSVC(
                class_weight="balanced"
            ),
            method="sigmoid",
            cv=5
        )
    }


# ============================================================
# 4. CREATE TF-IDF + CLASSIFIER PIPELINE
# ============================================================

def create_pipeline(classifier):

    return Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                stop_words=CUSTOM_STOP_WORDS,
                ngram_range=(1, 2),
                max_features=50000,
                sublinear_tf=True
            )
        ),

        (
            "classifier",
            classifier
        )
    ])


# ============================================================
# 5. METRIC CALCULATION
# ============================================================

def calculate_metrics(y_true, predictions):

    return {
        "accuracy": accuracy_score(
            y_true,
            predictions
        ),

        "macro_precision": precision_score(
            y_true,
            predictions,
            average="macro",
            zero_division=0
        ),

        "macro_recall": recall_score(
            y_true,
            predictions,
            average="macro",
            zero_division=0
        ),

        "macro_f1": f1_score(
            y_true,
            predictions,
            average="macro",
            zero_division=0
        )
    }


# ============================================================
# 6. LOAD AND VALIDATE DATASET
# ============================================================

def load_dataset():

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)

    required_columns = [
        "instruction",
        "intent"
    ]

    for column in required_columns:

        if column not in df.columns:
            raise ValueError(
                f"Required column missing: {column}"
            )

    df = df.dropna(
        subset=["instruction", "intent"]
    ).copy()

    df["instruction"] = (
        df["instruction"]
        .astype(str)
        .str.strip()
    )

    df["intent"] = (
        df["intent"]
        .astype(str)
        .str.strip()
    )

    # Remove empty customer messages or labels.
    df = df[
        (df["instruction"] != "") &
        (df["intent"] != "")
    ].copy()

    if df["intent"].nunique() < 2:
        raise ValueError(
            "At least two unique intents are required."
        )

    print("\nSUDARVA AI - DATASET INFORMATION")
    print("=" * 60)

    print("Total records:", len(df))
    print("Unique intents:", df["intent"].nunique())

    print("\nIntent distribution:")
    print(
        df["intent"]
        .value_counts()
        .sort_index()
        .to_string()
    )

    return df


# ============================================================
# 7. TRAIN / VALIDATION / TEST SPLIT
# ============================================================

def prepare_data(df):

    X = df["instruction"]
    y = df["intent"]

    # First split:
    # 85% for development, 15% for final testing.

    X_train_validation, X_test, y_train_validation, y_test = (
        train_test_split(
            X,
            y,
            test_size=0.15,
            random_state=123,
            stratify=y
        )
    )

    # Second split:
    # 70% training, 15% validation, 15% testing.

    validation_ratio = 0.15 / 0.85

    X_train, X_validation, y_train, y_validation = (
        train_test_split(
            X_train_validation,
            y_train_validation,
            test_size=validation_ratio,
            random_state=124,
            stratify=y_train_validation
        )
    )

    print("\nDATA SPLIT")
    print("=" * 60)

    print("Training records:", len(X_train))
    print("Validation records:", len(X_validation))
    print("Testing records:", len(X_test))

    return (
        X_train,
        X_validation,
        X_test,
        y_train,
        y_validation,
        y_test
    )


# ============================================================
# 8. TRAIN AND COMPARE MODELS
# ============================================================

def compare_models(
    X_train,
    X_validation,
    y_train,
    y_validation
):

    models = create_models()

    results = []
    trained_pipelines = {}

    print("\nMODEL TRAINING")
    print("=" * 60)

    for name, classifier in models.items():

        print(f"\nTraining {name}...")

        pipeline = create_pipeline(classifier)

        pipeline.fit(
            X_train,
            y_train
        )

        predictions = pipeline.predict(
            X_validation
        )

        metrics = calculate_metrics(
            y_validation,
            predictions
        )

        results.append({
            "model": name,
            **metrics
        })

        trained_pipelines[name] = pipeline

        print("Validation accuracy:", round(metrics["accuracy"], 4))
        print("Validation macro precision:", round(metrics["macro_precision"], 4))
        print("Validation macro recall:", round(metrics["macro_recall"], 4))
        print("Validation macro F1:", round(metrics["macro_f1"], 4))

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        by="macro_f1",
        ascending=False
    )

    # Save validation model comparison.
    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results_df.to_csv(
        REPORT_DIR / "model_comparison.csv",
        index=False
    )

    print("\nMODEL COMPARISON")
    print("=" * 60)

    print(
        results_df.to_string(index=False)
    )

    best_name = results_df.iloc[0]["model"]

    best_model = trained_pipelines[best_name]

    print("\nSELECTED MODEL:", best_name)
    print(
        "Best validation macro F1:",
        round(
            float(results_df.iloc[0]["macro_f1"]),
            4
        )
    )

    return best_name, best_model


# ============================================================
# 9. FINAL TRAINING AND TEST EVALUATION
# ============================================================

def evaluate_final_model(
    best_name,
    best_model,
    X_train,
    X_validation,
    X_test,
    y_train,
    y_validation,
    y_test
):

    print("\nFINAL MODEL TRAINING")
    print("=" * 60)

    # Combine training and validation data.
    # The test set remains excluded from training.

    X_final_train = pd.concat(
        [X_train, X_validation],
        ignore_index=True
    )

    y_final_train = pd.concat(
        [y_train, y_validation],
        ignore_index=True
    )

    best_model.fit(
        X_final_train,
        y_final_train
    )

    # Evaluate once on the held-out test set.
    test_predictions = best_model.predict(
        X_test
    )

    test_metrics = calculate_metrics(
        y_test,
        test_predictions
    )

    print("\nFINAL HOLDOUT TEST RESULTS")
    print("=" * 60)

    print("Selected model:", best_name)

    for metric_name, value in test_metrics.items():
        print(
            f"{metric_name}: {value:.4f}"
        )

    # Detailed classification report.
    print("\nCLASSIFICATION REPORT")
    print("=" * 60)

    print(
        classification_report(
            y_test,
            test_predictions,
            zero_division=0
        )
    )

    # Save classification report.
    report = classification_report(
        y_test,
        test_predictions,
        output_dict=True,
        zero_division=0
    )

    report_df = pd.DataFrame(report).transpose()

    report_df.to_csv(
        REPORT_DIR / "classification_report.csv"
    )

    # Generate confusion matrix.
    labels = best_model.classes_

    cm = confusion_matrix(
        y_test,
        test_predictions,
        labels=labels
    )

    cm_df = pd.DataFrame(
        cm,
        index=labels,
        columns=labels
    )

    cm_df.to_csv(
        REPORT_DIR / "confusion_matrix.csv"
    )

    # Save final model.
    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(
        best_model,
        MODEL_PATH
    )

    print("\nMODEL SAVED:")
    print(MODEL_PATH)

    print("\nEVALUATION REPORTS SAVED:")
    print(REPORT_DIR / "model_comparison.csv")
    print(REPORT_DIR / "classification_report.csv")
    print(REPORT_DIR / "confusion_matrix.csv")

    return test_metrics


# ============================================================
# 10. MAIN TRAINING FUNCTION
# ============================================================

def main():

    print("\n" + "=" * 60)
    print("SUDARVA AI - INTENT CLASSIFICATION TRAINING")
    print("=" * 60)

    # Load dataset.
    df = load_dataset()

    # Prepare stratified data splits.
    (
        X_train,
        X_validation,
        X_test,
        y_train,
        y_validation,
        y_test
    ) = prepare_data(df)

    # Train and compare candidate models.
    best_name, best_model = compare_models(
        X_train,
        X_validation,
        y_train,
        y_validation
    )

    # Retrain selected model and evaluate final performance.
    evaluate_final_model(
        best_name,
        best_model,
        X_train,
        X_validation,
        X_test,
        y_train,
        y_validation,
        y_test
    )

    print("\n" + "=" * 60)
    print("SUDARVA AI - TRAINING COMPLETED")
    print("=" * 60)


# ============================================================
# 11. EXECUTION
# ============================================================

if __name__ == "__main__":
    main()
