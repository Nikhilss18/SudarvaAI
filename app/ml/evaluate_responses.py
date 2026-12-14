
"""
SUDARVA AI
Response Intelligence v6
Automated Evaluation and CSV Reporting
"""

import csv
from pathlib import Path

from app.ml.response import RESPONSES, generate_response


# Project reports directory
REPORTS_DIR = Path(__file__).resolve().parents[2] / "reports"


def evaluate_responses():

    results = []

    # Identify duplicate templates
    template_counts = {}

    for template in RESPONSES.values():
        normalized = template.strip().lower()
        template_counts[normalized] = (
            template_counts.get(normalized, 0) + 1
        )

    # Evaluate individual templates
    for intent, template in RESPONSES.items():

        normalized = template.strip().lower()

        results.append({
            "intent": intent,
            "template_exists": bool(template.strip()),
            "response_length": len(template),
            "is_valid": bool(template.strip()),
            "is_duplicate": template_counts[normalized] > 1
        })

    total = len(results)

    valid = sum(
        item["is_valid"] for item in results
    )

    duplicate_count = sum(
        1 for item in results if item["is_duplicate"]
    )

    # Sentiment evaluation
    negative_response = generate_response(
        "get_invoice", "negative", "medium"
    )

    positive_response = generate_response(
        "get_invoice", "positive", "low"
    )

    sentiment_check = (
        "apologize" in negative_response.lower()
        and "thank you" in positive_response.lower()
    )

    # Priority evaluation
    high_response = generate_response(
        "payment_issue", "positive", "high"
    )

    priority_check = (
        "high priority" in high_response.lower()
    )

    # Quality checks
    quality_checks = {
        "all_templates_valid": valid == total,
        "no_duplicate_templates": duplicate_count == 0,
        "sentiment_handling": sentiment_check,
        "priority_handling": priority_check
    }

    passed_checks = sum(quality_checks.values())

    quality_score = (
        passed_checks / len(quality_checks) * 100
    )

    coverage = (
        valid / total * 100 if total else 0
    )

    report = {
        "total_templates": total,
        "valid_templates": valid,
        "invalid_templates": total - valid,
        "duplicate_templates": duplicate_count,
        "template_coverage": round(coverage, 2),
        "quality_score": round(quality_score, 2),
        "quality_checks": quality_checks,
        "status": (
            "PASSED"
            if all(quality_checks.values())
            else "NEEDS REVIEW"
        )
    }

    return report, results


def export_reports(report, results):

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Detailed evaluation CSV
    detail_path = REPORTS_DIR / "response_evaluation.csv"

    with open(
        detail_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [
            "intent",
            "template_exists",
            "response_length",
            "is_valid",
            "is_duplicate"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)

    # 2. Evaluation summary CSV
    summary_path = (
        REPORTS_DIR / "response_evaluation_summary.csv"
    )

    summary_rows = [
        ("total_templates", report["total_templates"]),
        ("valid_templates", report["valid_templates"]),
        ("invalid_templates", report["invalid_templates"]),
        ("duplicate_templates", report["duplicate_templates"]),
        ("template_coverage", report["template_coverage"]),
        ("quality_score", report["quality_score"]),
        ("status", report["status"])
    ]

    summary_rows.extend(
        report["quality_checks"].items()
    )

    with open(
        summary_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow(["metric", "value"])
        writer.writerows(summary_rows)

    print("\nCSV reports exported successfully:")
    print(detail_path)
    print(summary_path)


if __name__ == "__main__":

    report, results = evaluate_responses()

    print("\n" + "=" * 55)
    print("SUDARVA AI - RESPONSE EVALUATION REPORT")
    print("=" * 55)

    for key, value in report.items():
        print(f"{key}: {value}")

    print("=" * 55)

    export_reports(report, results)
