
import joblib

from pathlib import Path


# ==========================================
# VERIVHIRE - JOB CLASSIFIER INTERFACE
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    BASE_DIR / "models" / "emscad_job_classifier.joblib"
)


class JobPostingClassifier:

    def __init__(self, threshold=0.50):

        self.threshold = threshold
        self.model = None

        self.load_model()

    def load_model(self):

        if not MODEL_PATH.exists():

            raise FileNotFoundError(
                f"Model unavailable: {MODEL_PATH}"
            )

        self.model = joblib.load(MODEL_PATH)

    def predict(self, text):

        if not isinstance(text, str):

            raise TypeError(
                "Input must be a string."
            )

        text = text.strip()

        if not text:

            raise ValueError(
                "Input cannot be empty."
            )

        probabilities = self.model.predict_proba([text])[0]

        classes = list(
            self.model.named_steps["classifier"].classes_
        )

        fraud_index = classes.index(1)
        legitimate_index = classes.index(0)

        fraud_probability = float(
            probabilities[fraud_index]
        )

        legitimate_probability = float(
            probabilities[legitimate_index]
        )

        prediction = (
            "FRAUDULENT"
            if fraud_probability >= self.threshold
            else "LEGITIMATE"
        )

        return {
            "prediction": prediction,
            "fraud_probability": round(
                fraud_probability, 4
            ),
            "legitimate_probability": round(
                legitimate_probability, 4
            ),
            "threshold": self.threshold,
            "model": "Logistic Regression",
            "model_status": "available"
        }


if __name__ == "__main__":

    classifier = JobPostingClassifier()

    sample = """
    Work from home internship.
    Pay Rs 999 registration fee to secure your position.
    """

    print(classifier.predict(sample))
