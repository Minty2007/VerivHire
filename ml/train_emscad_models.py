
import json
import joblib
import pandas as pd

from pathlib import Path

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer

from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression

from sklearn.model_selection import StratifiedGroupKFold, cross_validate

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    average_precision_score,
    roc_auc_score
)


# ==========================================
# VERIVHIRE - EMSCAD MODEL TRAINING
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

TRAIN_PATH = (
    BASE_DIR / "data" / "processed" / "splits" / "train.csv"
)

TEST_PATH = (
    BASE_DIR / "data" / "processed" / "splits" / "test.csv"
)

MODEL_DIR = BASE_DIR / "models"

RESULT_DIR = BASE_DIR / "reports"

RANDOM_STATE = 42


def create_pipeline(classifier):

    return Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                strip_accents="unicode",
                ngram_range=(1, 2),
                min_df=2,
                max_df=0.98,
                max_features=100000,
                sublinear_tf=True
            )
        ),
        ("classifier", classifier)
    ])


def evaluate_model(name, pipeline, X_train, y_train, groups):

    print(f"\n========== {name} CROSS-VALIDATION ==========")

    cv = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=RANDOM_STATE
    )

    scoring = {
        "precision": "precision",
        "recall": "recall",
        "f1": "f1",
        "pr_auc": "average_precision",
        "roc_auc": "roc_auc"
    }

    results = cross_validate(
        pipeline,
        X_train,
        y_train,
        cv=cv,
        groups=groups,
        scoring=scoring,
        n_jobs=-1,
        error_score="raise"
    )

    summary = {}

    for metric in scoring:

        scores = results[f"test_{metric}"]

        summary[metric] = float(scores.mean())

        print(
            f"{metric.upper()}: "
            f"{scores.mean():.4f} "
            f"(+/- {scores.std():.4f})"
        )

    return summary


def main():

    print("\n========== VERIVHIRE MODEL TRAINING ==========")

    if not TRAIN_PATH.exists() or not TEST_PATH.exists():

        raise FileNotFoundError(
            "Training or testing dataset not found."
        )

    train_df = pd.read_csv(TRAIN_PATH)
    test_df = pd.read_csv(TEST_PATH)

    X_train = train_df["text"]
    y_train = train_df["fraudulent"]

    X_test = test_df["text"]
    y_test = test_df["fraudulent"]

    # Reconstruct exact-text groups for CV
    groups = pd.factorize(
        X_train
        .str.lower()
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )[0]

    print("\nTraining records:", len(train_df))
    print("Testing records:", len(test_df))

    # Define candidate models
    models = {
        "Multinomial Naive Bayes": create_pipeline(
            MultinomialNB(class_prior=[0.5, 0.5])
        ),

        "Logistic Regression": create_pipeline(
            LogisticRegression(
                class_weight="balanced",
                max_iter=2000,
                random_state=RANDOM_STATE
            )
        )
    }

    summaries = {}

    # Cross-validation on training data only
    for name, pipeline in models.items():

        summaries[name] = evaluate_model(
            name,
            pipeline,
            X_train,
            y_train,
            groups
        )

    # Select model using mean PR-AUC
    best_name = max(
        summaries,
        key=lambda name: summaries[name]["pr_auc"]
    )

    best_pipeline = models[best_name]

    print("\n========== MODEL SELECTION ==========")

    print("Selected model:", best_name)
    print("Selection metric: Mean cross-validation PR-AUC")

    # Fit selected model on complete training set
    best_pipeline.fit(X_train, y_train)

    # Final evaluation on untouched test set
    predictions = best_pipeline.predict(X_test)

    probabilities = best_pipeline.predict_proba(X_test)[:, 1]

    print("\n========== FINAL TEST EVALUATION ==========")

    print("\nClassification report:")

    print(
        classification_report(
            y_test,
            predictions,
            target_names=["LEGITIMATE", "FRAUDULENT"],
            digits=4
        )
    )

    matrix = confusion_matrix(y_test, predictions)

    print("\nConfusion matrix:")
    print(matrix)

    pr_auc = average_precision_score(
        y_test,
        probabilities
    )

    roc_auc = roc_auc_score(
        y_test,
        probabilities
    )

    print("\nPR-AUC:", round(pr_auc, 4))
    print("ROC-AUC:", round(roc_auc, 4))

    # Save selected pipeline
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    model_path = MODEL_DIR / "emscad_job_classifier.joblib"

    joblib.dump(best_pipeline, model_path)

    # Save evaluation results
    RESULT_DIR.mkdir(parents=True, exist_ok=True)

    report = {
        "selected_model": best_name,
        "selection_metric": "mean_cv_pr_auc",
        "cross_validation": summaries,
        "test_pr_auc": float(pr_auc),
        "test_roc_auc": float(roc_auc),
        "confusion_matrix": matrix.tolist(),
        "training_records": len(train_df),
        "testing_records": len(test_df)
    }

    report_path = RESULT_DIR / "emscad_model_evaluation.json"

    with open(report_path, "w", encoding="utf-8") as file:

        json.dump(report, file, indent=4)

    print("\n========== SAVED OUTPUTS ==========")

    print("Selected model:")
    print(model_path)

    print("\nEvaluation report:")
    print(report_path)

    print("\n========== TRAINING COMPLETE ==========")


if __name__ == "__main__":

    main()
