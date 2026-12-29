
"""
VerivHire - Hybrid Detection Engine

Combines rule-based detection and ML predictions
to produce a final scam-risk verdict.
"""

from engine.detection_engine import analyze_text
from engine.ml_interface import get_ml_prediction


# Minimum ML confidence required to use an ML prediction
ML_CONFIDENCE_THRESHOLD = 0.70

# Classification order from lowest to highest risk
RISK_ORDER = {
    "SAFE": 0,
    "SUSPICIOUS": 1,
    "LIKELY_SCAM": 2
}


def analyze_message(text: str) -> dict:
    """
    Analyse a message using rule-based and ML systems.

    If ML is unavailable, the rule-based result is used.
    If both systems disagree, the more cautious verdict
    is selected when ML confidence is sufficient.
    """

    if not isinstance(text, str) or not text.strip():
        return {
            "final_verdict": "SAFE",
            "rule_verdict": "SAFE",
            "ml_verdict": None,
            "ml_status": "unavailable",
            "risk_score": 0,
            "matched_flags": [],
            "decision_reason": "Empty or invalid input."
        }

    # 1. Rule-based detection
    rule_result = analyze_text(text)
    rule_verdict = rule_result.verdict

    # 2. ML prediction
    ml_result = get_ml_prediction(text)

    ml_verdict = ml_result.get("prediction")
    probabilities = ml_result.get("probabilities")
    ml_status = ml_result.get("model_status")

    # 3. If ML is unavailable, use rule-based verdict
    if ml_status != "available":
        return {
            "final_verdict": rule_verdict,
            "rule_verdict": rule_verdict,
            "ml_verdict": None,
            "ml_status": "unavailable",
            "risk_score": rule_result.risk_score,
            "matched_flags": rule_result.matched_flags,
            "decision_reason": "ML unavailable; rule-based verdict used."
        }

    # 4. Check ML confidence
    ml_confidence = probabilities.get(ml_verdict, 0.0)

    # 5. Apply the hybrid decision policy
    if ml_confidence < ML_CONFIDENCE_THRESHOLD:
        final_verdict = rule_verdict
        reason = "ML confidence below threshold; rule-based verdict used."

    else:
        # Select the more cautious verdict when systems disagree
        final_verdict = max(
            [rule_verdict, ml_verdict],
            key=lambda verdict: RISK_ORDER[verdict]
        )

        if rule_verdict == ml_verdict:
            reason = "Rule-based and ML predictions agree."
        else:
            reason = "Predictions disagree; more cautious verdict selected."

    # 6. Return combined result
    return {
        "final_verdict": final_verdict,
        "rule_verdict": rule_verdict,
        "ml_verdict": ml_verdict,
        "ml_status": ml_status,
        "ml_probabilities": probabilities,
        "risk_score": rule_result.risk_score,
        "matched_flags": rule_result.matched_flags,
        "decision_reason": reason
    }
