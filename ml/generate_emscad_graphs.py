
import json
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

from sklearn.metrics import (
    precision_recall_curve,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)


# ==========================================
# VERIVHIRE - MODEL VISUALISATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = BASE_DIR / "reports"

OOF_PATH = REPORT_DIR / "emscad_oof_predictions.csv"

TEST_REPORT_PATH = (
    REPORT_DIR / "emscad_final_threshold_evaluation.json"
)

FIGURE_DIR = REPORT_DIR / "figures"


def plot_confusion_matrices(report):

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    for ax, threshold in zip(axes, ["0.45", "0.5"]):

        matrix = report["threshold_results"][threshold][
            "confusion_matrix"
        ]

        ax.imshow(matrix, interpolation="nearest", cmap="Blues")

        ax.set_title(f"Threshold = {threshold}", fontsize=13)

        ax.set_xticks([0, 1])
        ax.set_yticks([0, 1])

        ax.set_xticklabels(["Legitimate", "Fraudulent"])
        ax.set_yticklabels(["Legitimate", "Fraudulent"])

        ax.set_xlabel("Predicted label")
        ax.set_ylabel("Actual label")

        for i in range(2):
            for j in range(2):

                ax.text(
                    j,
                    i,
                    str(matrix[i][j]),
                    ha="center",
                    va="center",
                    fontsize=14,
                    color="black"
                )

    fig.suptitle(
        "VerivHire - Confusion Matrix Comparison",
        fontsize=15
    )

    fig.tight_layout()

    fig.savefig(
        FIGURE_DIR / "confusion_matrix_comparison.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)


def plot_threshold_metrics(oof):

    thresholds = [
        round(value, 2)
        for value in [x / 100 for x in range(20, 81, 5)]
    ]

    precision_values = []
    recall_values = []
    f1_values = []

    for threshold in thresholds:

        predictions = (
            oof["fraud_probability"] >= threshold
        ).astype(int)

        precision_values.append(
            precision_score(
                oof["actual"],
                predictions,
                zero_division=0
            )
        )

        recall_values.append(
            recall_score(
                oof["actual"],
                predictions,
                zero_division=0
            )
        )

        f1_values.append(
            f1_score(
                oof["actual"],
                predictions,
                zero_division=0
            )
        )

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.plot(
        thresholds,
        precision_values,
        marker="o",
        label="Precision"
    )

    ax.plot(
        thresholds,
        recall_values,
        marker="o",
        label="Recall"
    )

    ax.plot(
        thresholds,
        f1_values,
        marker="o",
        label="F1-score"
    )

    ax.set_title(
        "Classification Metrics Across Thresholds"
    )

    ax.set_xlabel("Classification threshold")
    ax.set_ylabel("Score")

    ax.set_ylim(0, 1.05)

    ax.grid(alpha=0.3)
    ax.legend()

    fig.tight_layout()

    fig.savefig(
        FIGURE_DIR / "threshold_metrics.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)


def plot_precision_recall_curve(oof):

    precision, recall, _ = precision_recall_curve(
        oof["actual"],
        oof["fraud_probability"]
    )

    fig, ax = plt.subplots(figsize=(8, 6))

    ax.plot(recall, precision)

    ax.set_title(
        "VerivHire - Precision Recall Curve"
    )

    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.05)

    ax.grid(alpha=0.3)

    fig.tight_layout()

    fig.savefig(
        FIGURE_DIR / "precision_recall_curve.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)


def main():

    print("\n========== VERIVHIRE MODEL VISUALISATION ==========")

    if not OOF_PATH.exists():
        raise FileNotFoundError(OOF_PATH)

    if not TEST_REPORT_PATH.exists():
        raise FileNotFoundError(TEST_REPORT_PATH)

    FIGURE_DIR.mkdir(parents=True, exist_ok=True)

    oof = pd.read_csv(OOF_PATH)

    with open(
        TEST_REPORT_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        report = json.load(file)

    print("\nGenerating confusion matrix comparison...")

    plot_confusion_matrices(report)

    print("Generating threshold metrics graph...")

    plot_threshold_metrics(oof)

    print("Generating precision-recall curve...")

    plot_precision_recall_curve(oof)

    print("\n========== GRAPHS GENERATED ==========")

    print("Output directory:", FIGURE_DIR)

    for path in FIGURE_DIR.glob("*.png"):
        print("-", path.name)

    print("\nVISUALISATION COMPLETE")


if __name__ == "__main__":
    main()
