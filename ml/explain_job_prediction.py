
import joblib
import numpy as np

from pathlib import Path


# ==========================================
# VERIVHIRE - PREDICTION EXPLAINABILITY
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    BASE_DIR / "models" / "emscad_job_classifier.joblib"
)


def explain_prediction(model, text, top_n=10):

    pipeline = model

    vectorizer = pipeline.named_steps["tfidf"]
    classifier = pipeline.named_steps["classifier"]

    # Convert input text into TF-IDF features
    features = vectorizer.transform([text])

    # Get model coefficients
    coefficients = classifier.coef_[0]

    # Get feature names
    feature_names = vectorizer.get_feature_names_out()

    # Calculate contribution of each active feature
    contributions = features.multiply(coefficients).toarray()[0]

    active_indices = np.flatnonzero(features.toarray()[0])

    explanations = []

    for index in active_indices:

        explanations.append({
            "feature": feature_names[index],
            "contribution": float(contributions[index]),
            "tfidf": float(features[0, index])
        })

    # Sort by contribution
    fraud_features = sorted(
        explanations,
        key=lambda x: x["contribution"],
        reverse=True
    )

    legitimate_features = sorted(
        explanations,
        key=lambda x: x["contribution"]
    )

    probabilities = pipeline.predict_proba([text])[0]

    fraud_probability = float(probabilities[1])

    prediction = (
        "FRAUDULENT"
        if fraud_probability >= 0.50
        else "LEGITIMATE"
    )

    print("\n========== PREDICTION EXPLANATION ==========")

    print("\nPrediction:", prediction)

    print(
        "Fraud probability:",
        round(fraud_probability, 4)
    )

    print("\nTOP FRAUD-INDICATING FEATURES")

    for item in fraud_features[:top_n]:

        print(
            f"{item['feature']:<30}"
            f"Contribution: {item['contribution']:.5f}"
        )

    print("\nTOP LEGITIMATE-INDICATING FEATURES")

    for item in legitimate_features[:top_n]:

        print(
            f"{item['feature']:<30}"
            f"Contribution: {item['contribution']:.5f}"
        )

    print("\n========== EXPLANATION COMPLETE ==========")


def main():

    print("\nLoading VerivHire classifier...")

    if not MODEL_PATH.exists():

        raise FileNotFoundError(MODEL_PATH)

    model = joblib.load(MODEL_PATH)

    test_message = """
    Congratulations! You have been selected for
    a work from home internship. Pay Rs 999 as
    a registration fee to secure your position.
    No interview required. Limited seats available.
    """

    explain_prediction(model, test_message)


if __name__ == "__main__":

    main()

