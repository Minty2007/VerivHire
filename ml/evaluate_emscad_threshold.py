
import json
import joblib
import pandas as pd

from pathlib import Path

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
    fbeta_score,
    average_precision_score,
    roc_auc_score
)


# ==========================================
# VERIVHIRE - FINAL THRESHOLD EVALUATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    BASE_DIR / "models" / "emscad_job_classifier.joblib"
)

TEST_PATH = (
    BASE_DIR / "data" / "processed" / "splits" / "test.csv"
)

OUTPUT_DIR = BASE_DIR / "reports"

THRESHOLDS = [0.45, 0.50]


def main():

    print("\n========== FINAL THRESHOLD EVALUATION ==========")

    if not MODEL_PATH.exists():
        raise FileNotFoundError(MODEL_PATH)

    if not TEST_PATH.exists():
        raise FileNotFoundError(TEST_PATH)

    print("\nLoading trained model...")

    model = joblib.load(MODEL_PATH)

    test_df = pd.read_csv(TEST_PATH)

    X_test = test_df["text"]
    y_test = test_df["fraudulent"]

    print("Test records:", len(test_df))

    # Generate probabilities using the saved pipeline
    probabilities = model.predict_proba(X_test)[:, 1]

    results = {}

    print("\n========== THRESHOLD COMPARISON ==========")

    for threshold in THRESHOLDS:

        predictions = (
            probabilities >= threshold
        ).astype(int)

        precision = precision_score(
            y_test, predictions, zero_division=0
        )

        recall = recall_score(
            y_test, predictions, zero_division=0
        )

        f1 = f1_score(
            y_test, predictions, zero_division=0
        )

        f2 = fbeta_score(
            y_test, predictions, beta=2, zero_division=0
        )

        matrix = confusion_matrix(
            y_test,
            predictions,
            labels=[0, 1]
        )

        results[str(threshold)] = {
            "threshold": threshold,
            "precision": float(precision),
            "recall": float(recall),
            "f1": float(f1),
            "f2": float(f2),
            "confusion_matrix": matrix.tolist(),
            "fraud_detected": int(matrix[1, 1]),
            "fraud_missed": int(matrix[1, 0]),
            "false_alarms": int(matrix[0, 1])
        }

        print(f"\nThreshold: {threshold}")

        print("Precision:", round(precision, 4))
        print("Recall:", round(recall, 4))
        print("F1:", round(f1, 4))
        print("F2:", round(f2, 4))

        print("\nConfusion matrix:")
        print(matrix)

        print("\nClassification report:")

        print(
            classification_report(
                y_test,
                predictions,
                target_names=[
                    "LEGITIMATE",
                    "FRAUDULENT"
                ],
                digits=4,
                zero_division=0
            )
        )

    # Threshold-independent ranking metrics
    pr_auc = average_precision_score(
        y_test,
        probabilities
    )

    roc_auc = roc_auc_score(
        y_test,
        probabilities
    )

    print("\n========== RANKING METRICS ==========")

    print("PR-AUC:", round(pr_auc, 4))
    print("ROC-AUC:", round(roc_auc, 4))

    # Save report
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report = {
        "evaluation_dataset": "Untouched EMSCAD test set",
        "test_records": len(test_df),
        "pr_auc": float(pr_auc),
        "roc_auc": float(roc_auc),
        "threshold_results": results
    }

    output_path = (
        OUTPUT_DIR / "emscad_final_threshold_evaluation.json"
    )

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(report, file, indent=4)

    print("\nEvaluation report saved:")
    print(output_path)

    print("\n========== EVALUATION COMPLETE ==========")


if __name__ == "__main__":
    main()
