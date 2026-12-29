"""
VerivHire — Rule Engine Evaluation Script
============================================
Runs the rule-based detection engine (engine/detection_engine.py) against
the sample labelled dataset (data/sample_labelled_dataset.csv) and prints
accuracy, precision, and recall.

STATUS: Works on the small starter dataset (15 rows) included in this
repo. This is NOT the final TRL 3 validation — that requires the full
dataset Member 2 is building (target: several hundred labelled examples
across channels, per the project roadmap, Weeks 1-6). This script exists
so the evaluation methodology is already wired up and ready to run
against the larger dataset the moment it's ready — swap the CSV path
and the results below become the real reported numbers.

NOTE ON VERDICT MAPPING: the rule engine outputs three verdicts (SAFE,
SUSPICIOUS, LIKELY_SCAM). For binary accuracy/precision/recall against
the two-class dataset labels (scam / legitimate), SUSPICIOUS is currently
counted as a "scam" prediction (conservative — flags anything not clearly
safe). This mapping choice is called out explicitly since it directly
affects the reported numbers and should be revisited once real
false-positive costs are understood from user testing.
"""

import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from engine.detection_engine import analyze_text


def load_dataset(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


def evaluate(dataset_path):
    rows = load_dataset(dataset_path)

    tp = fp = tn = fn = 0
    results = []

    for row in rows:
        text = row["text"]
        true_label = row["label"].strip().lower()  # "scam" or "legitimate"

        result = analyze_text(text)
        # SUSPICIOUS and LIKELY_SCAM both count as a "scam" prediction (see module docstring)
        predicted_scam = result.verdict in ("SUSPICIOUS", "LIKELY_SCAM")
        actual_scam = true_label == "scam"

        if predicted_scam and actual_scam:
            tp += 1
        elif predicted_scam and not actual_scam:
            fp += 1
        elif not predicted_scam and not actual_scam:
            tn += 1
        else:
            fn += 1

        results.append({
            "text": text[:60] + "...",
            "true_label": true_label,
            "predicted_verdict": result.verdict,
            "risk_score": result.risk_score,
            "correct": predicted_scam == actual_scam,
        })

    total = tp + fp + tn + fn
    accuracy = (tp + tn) / total if total else 0
    precision = tp / (tp + fp) if (tp + fp) else 0
    recall = tp / (tp + fn) if (tp + fn) else 0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0

    return {
        "results": results,
        "confusion_matrix": {"tp": tp, "fp": fp, "tn": tn, "fn": fn},
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


if __name__ == "__main__":
    dataset_path = os.path.join(os.path.dirname(__file__), "..", "data", "sample_labelled_dataset.csv")
    report = evaluate(dataset_path)

    print("=" * 70)
    print("VerivHire Rule Engine — Evaluation on Sample Dataset (n=15)")
    print("=" * 70)
    for r in report["results"]:
        mark = "correct" if r["correct"] else "WRONG"
        print(f"[{mark:7}] true={r['true_label']:10} pred={r['predicted_verdict']:12} "
              f"score={r['risk_score']:3}  {r['text']}")

    cm = report["confusion_matrix"]
    print("\nConfusion matrix:", cm)
    print(f"Accuracy:  {report['accuracy']*100:.1f}%")
    print(f"Precision: {report['precision']*100:.1f}%")
    print(f"Recall:    {report['recall']*100:.1f}%")
    print(f"F1 score:  {report['f1']*100:.1f}%")
    print("\nNOTE: This is a 15-row starter dataset for pipeline testing only.")
    print("Full TRL 3 validation numbers require the complete labelled")
    print("dataset (Member 2's task, target: several hundred examples).")
