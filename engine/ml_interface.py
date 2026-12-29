
"""
VerivHire - ML Integration Interface

Connects the backend to the ML prediction module.
The trained ML model is developed and maintained separately.

Expected module: ml.predict
Expected function: predict_message(text)

If the ML module or trained model is unavailable,
this interface returns an unavailable status.
It never generates fake predictions.
"""

import importlib
import math


# The three supported classification labels
VALID_CLASSES = {
    "SAFE",
    "SUSPICIOUS",
    "LIKELY_SCAM"
}


def get_ml_prediction(text: str) -> dict:
    """
    Request a prediction from the actual ML pipeline.

    Returns a structured response containing:
    - prediction
    - probabilities
    - model_status

    If the model is unavailable or returns invalid data,
    an unavailable response is returned.
    """

    if not isinstance(text, str) or not text.strip():
        return {
            "prediction": None,
            "probabilities": None,
            "model_status": "unavailable",
            "error": "Input text is empty or invalid."
        }

    try:
        # Import the ML prediction module developed by the ML teammate
        ml_module = importlib.import_module("ml.predict")

        # Get the agreed prediction function
        predict_function = getattr(
            ml_module,
            "predict_message",
            None
        )

        if not callable(predict_function):
            raise AttributeError(
                "predict_message function is not available."
            )

        # Request a prediction from the actual trained model
        result = predict_function(text)

        if not isinstance(result, dict):
            raise ValueError("ML response must be a dictionary.")

        prediction = result.get("prediction")
        probabilities = result.get("probabilities")

        # Validate the predicted class
        if prediction not in VALID_CLASSES:
            raise ValueError("Invalid or missing prediction label.")

        # Validate the probability dictionary
        if not isinstance(probabilities, dict):
            raise ValueError("Invalid probability response.")

        if set(probabilities.keys()) != VALID_CLASSES:
            raise ValueError("Probability classes do not match.")

        validated_probabilities = {}

        for label in VALID_CLASSES:
            value = probabilities[label]

            if isinstance(value, bool):
                raise ValueError("Invalid probability value.")

            if not isinstance(value, (int, float)):
                raise ValueError("Probability must be numeric.")

            value = float(value)

            if not math.isfinite(value) or not 0 <= value <= 1:
                raise ValueError("Probability must be between 0 and 1.")

            validated_probabilities[label] = value

        # Probabilities should approximately sum to 1
        probability_total = sum(validated_probabilities.values())

        if not math.isclose(
            probability_total,
            1.0,
            rel_tol=0,
            abs_tol=0.001
        ):
            raise ValueError("Probabilities must sum to approximately 1.")

        return {
            "prediction": prediction,
            "probabilities": validated_probabilities,
            "model_status": "available"
        }

    except Exception as error:
        return {
            "prediction": None,
            "probabilities": None,
            "model_status": "unavailable",
            "error": str(error)
        }
