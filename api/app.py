
"""
VerivHire — Backend API
========================

Flask API exposing the hybrid scam detection engine
and job posting verifier.

Endpoints:
    GET  /health
    POST /check-message
    POST /check-posting

Supports:
    - Rule-based detection
    - ML integration interface
    - Hybrid verdict generation
    - Job posting verification
    - Input validation
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Flask, request, jsonify
from flask_cors import CORS

from engine.hybrid_engine import analyze_message
from engine.job_posting_verifier import verify_posting


app = Flask(__name__)

# Allow Chrome Extension and other permitted clients
# to communicate with the backend.
CORS(app)


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "VerivHire backend (prototype)"
    }), 200


# --------------------------------------------------
# MESSAGE SCAM DETECTION
# --------------------------------------------------

@app.route("/check-message", methods=["POST"])
def check_message():
    """
    Expects JSON:

    {
        "text": "Internship message...",
        "channel": "whatsapp"
    }

    Returns rule-based and ML hybrid detection results.
    """

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must contain valid JSON."
        }), 400

    text = data.get("text", "")
    channel = data.get("channel", "unknown")

    # Validate input type
    if not isinstance(text, str):
        return jsonify({
            "error": "text must be a string"
        }), 400

    # Validate empty input
    if not text.strip():
        return jsonify({
            "error": "text field is required and cannot be empty"
        }), 400

    # Validate channel
    if not isinstance(channel, str):
        return jsonify({
            "error": "channel must be a string"
        }), 400

    # Run hybrid detection
    result = analyze_message(text)

    return jsonify({
        "channel": channel,

        "rule_engine": {
            "verdict": result["rule_verdict"],
            "risk_score": result["risk_score"],
            "matched_flags": result["matched_flags"]
        },

        "ml_verdict": result["ml_verdict"],
        "ml_status": result["ml_status"],
        "ml_probabilities": result.get("ml_probabilities"),

        "combined_verdict": result["final_verdict"],
        "decision_reason": result["decision_reason"]
    }), 200


# --------------------------------------------------
# JOB POSTING VERIFICATION
# --------------------------------------------------

@app.route("/check-posting", methods=["POST"])
def check_posting():
    """
    Expects JSON:

    {
        "text": "Job or internship posting..."
    }

    Returns job posting verification results.
    """

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must contain valid JSON."
        }), 400

    text = data.get("text", "")

    # Validate input type
    if not isinstance(text, str):
        return jsonify({
            "error": "text must be a string"
        }), 400

    # Validate empty input
    if not text.strip():
        return jsonify({
            "error": "text field is required and cannot be empty"
        }), 400

    # Run job posting verification
    result = verify_posting(text)

    return jsonify({
        "posting_verdict": result.verdict,
        "risk_score": result.risk_score,
        "flags": result.flags,
        "notes": result.notes
    }), 200


# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port,
        debug=True
    )
