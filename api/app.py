"""
VerivHire — Backend API (Prototype)
=====================================
Minimal Flask API that exposes the rule-based detection engine and the
job posting verifier over HTTP, so the Chrome extension (and later, the
Telegram/WhatsApp bots) can call a single shared backend instead of each
reimplementing the detection logic.

STATUS: Functional for local testing. NOT YET DEPLOYED anywhere (that's
a Week 20-24 task per the roadmap). NOT YET connected to the ML classifier
(Member 2's Weeks 10-16 task) — /check-message currently returns only the
rule-based verdict; the response schema already has a `ml_verdict: null`
placeholder field so the extension/bot code can be written against the
final shape now, before the classifier exists.

Run locally with:
    pip install flask flask-cors
    python api/app.py
Then POST to http://localhost:5000/check-message or /check-posting
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Flask, request, jsonify
from flask_cors import CORS

from engine.hybrid_engine import analyze_message
from engine.job_posting_verifier import verify_posting

app = Flask(__name__)
CORS(app)  # needed so the Chrome extension (different origin) can call this


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "VerivHire backend (prototype)"})


@app.route("/check-message", methods=["POST"])
def check_message():
    """
    Expects JSON:
    {
        "text": "...",
        "channel": "whatsapp|telegram|email|other"
    }

    Returns the hybrid detection result.
    """

    data = request.get_json(silent=True) or {}

    text = data.get("text", "")
    channel = data.get("channel", "unknown")

    if not isinstance(text, str) or not text.strip():
        return jsonify({
            "error": "text field is required and cannot be empty"
        }), 400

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
    })


@app.route("/check-posting", methods=["POST"])
def check_posting():
    """
    Expects JSON: { "text": "..." } — a job/internship posting, not a chat message.
    """
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")

    if not text.strip():
        return jsonify({"error": "text field is required and cannot be empty"}), 400

    result = verify_posting(text)

    return jsonify({
        "posting_verdict": result.verdict,
        "risk_score": result.risk_score,
        "flags": result.flags,
        "notes": result.notes,
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
