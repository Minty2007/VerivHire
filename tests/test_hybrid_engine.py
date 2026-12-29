
"""
VerivHire - Hybrid Engine Tests

Tests the hybrid detection engine using controlled ML responses.
No trained ML model is required for these tests.
"""

from engine.hybrid_engine import analyze_message


def mock_ml_response(
    prediction="SAFE",
    safe=1.0,
    suspicious=0.0,
    likely_scam=0.0
):
    """Create a controlled ML response for testing."""

    return {
        "prediction": prediction,
        "probabilities": {
            "SAFE": safe,
            "SUSPICIOUS": suspicious,
            "LIKELY_SCAM": likely_scam
        },
        "model_status": "available"
    }


# TEST 1: Empty input
def test_empty_input():
    result = analyze_message("")

    assert result["final_verdict"] == "SAFE"
    assert result["risk_score"] == 0
    assert result["matched_flags"] == []


# TEST 2: ML unavailable
def test_ml_unavailable_fallback(monkeypatch):
    def fake_ml(text):
        return {
            "prediction": None,
            "probabilities": None,
            "model_status": "unavailable"
        }

    monkeypatch.setattr(
        "engine.hybrid_engine.get_ml_prediction",
        fake_ml
    )

    result = analyze_message(
        "Congratulations! Pay Rs 499 registration fee to confirm your internship."
    )

    assert result["ml_status"] == "unavailable"
    assert result["ml_verdict"] is None
    assert result["final_verdict"] == "SUSPICIOUS"
    assert result["risk_score"] == 50


# TEST 3: Rule engine and ML agree
def test_models_agree(monkeypatch):
    monkeypatch.setattr(
        "engine.hybrid_engine.get_ml_prediction",
        lambda text: mock_ml_response(
            prediction="SAFE",
            safe=0.90,
            suspicious=0.05,
            likely_scam=0.05
        )
    )

    result = analyze_message(
        "Thank you for applying. Your interview is scheduled for Monday."
    )

    assert result["rule_verdict"] == "SAFE"
    assert result["ml_verdict"] == "SAFE"
    assert result["final_verdict"] == "SAFE"


# TEST 4: Rule engine and ML disagree
def test_models_disagree_uses_cautious_verdict(monkeypatch):
    monkeypatch.setattr(
        "engine.hybrid_engine.get_ml_prediction",
        lambda text: mock_ml_response(
            prediction="SAFE",
            safe=0.90,
            suspicious=0.05,
            likely_scam=0.05
        )
    )

    result = analyze_message(
        "Congratulations! Pay Rs 499 registration fee to confirm your internship."
    )

    assert result["rule_verdict"] == "SUSPICIOUS"
    assert result["ml_verdict"] == "SAFE"
    assert result["final_verdict"] == "SUSPICIOUS"


# TEST 5: ML confidence below threshold
def test_low_ml_confidence_uses_rule_verdict(monkeypatch):
    monkeypatch.setattr(
        "engine.hybrid_engine.get_ml_prediction",
        lambda text: mock_ml_response(
            prediction="LIKELY_SCAM",
            safe=0.20,
            suspicious=0.20,
            likely_scam=0.60
        )
    )

    result = analyze_message(
        "Congratulations! Pay Rs 499 registration fee to confirm your internship."
    )

    assert result["ml_verdict"] == "LIKELY_SCAM"
    assert result["final_verdict"] == "SUSPICIOUS"
    assert "below threshold" in result["decision_reason"]
