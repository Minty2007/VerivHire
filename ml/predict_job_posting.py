
import joblib

from pathlib import Path


# ==========================================
# VERIVHIRE - JOB POSTING PREDICTION ENGINE
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    BASE_DIR / "models" / "emscad_job_classifier.joblib"
)

DEFAULT_THRESHOLD = 0.50


class JobPostingPredictor:

    def __init__(self, threshold=DEFAULT_THRESHOLD):

        self.threshold = threshold
        self.model = None

        self.load_model()

    def load_model(self):

        if not MODEL_PATH.exists():

            raise FileNotFoundError(
                f"Trained model not found: {MODEL_PATH}"
            )

        self.model = joblib.load(MODEL_PATH)

        print("VerivHire job classifier loaded successfully.")

    def predict_job_posting(self, text):

        if not isinstance(text, str):

            raise TypeError(
                "Job posting must be provided as a string."
            )

        text = text.strip()

        if not text:

            raise ValueError(
                "Job posting cannot be empty."
            )

        probabilities = self.model.predict_proba([text])[0]

        classes = list(
            self.model.named_steps["classifier"].classes_
        )

        fraudulent_index = classes.index(1)
        legitimate_index = classes.index(0)

        fraud_probability = float(
            probabilities[fraudulent_index]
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


# ==========================================
# MANUAL TESTING
# ==========================================

def main():

    predictor = JobPostingPredictor()

    test_messages = [

        """
        Marketing Internship at a reputed company.
        Candidates should apply through our official
        company careers portal. No registration fee.
        """,

        """
        Congratulations! You have been selected for
        a work from home internship. Pay Rs 999 as
        a registration fee to secure your position.
        No interview required. Limited seats available.
        """
    ]

    for index, message in enumerate(test_messages, start=1):

        print("\n========== TEST", index, "==========")

        result = predictor.predict_job_posting(message)

        for key, value in result.items():

            print(f"{key}: {value}")


if __name__ == "__main__":

    main()
