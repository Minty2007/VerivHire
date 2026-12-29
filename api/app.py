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

from engine.detection_engine import analyze_text
from engine.job_posting_verifier import verify_posting

app = Flask(__name__)
CORS(app)  # needed so the Chrome extension (different origin) can call this


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "VerivHire backend (prototype)"})


@app.route("/check-message", methods=["POST"])
def check_message():
    """
    Expects JSON: { "text": "...", "channel": "whatsapp|telegram|email|other" }
    Returns the rule-engine verdict. `ml_verdict` is a placeholder for the
    not-yet-built ML classifier layer (Member 2, Weeks 10-16) — kept in the
    response now so downstream code (extension/bots) doesn't need to change
    shape later, only start receiving a real value instead of null.
    """
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    channel = data.get("channel", "unknown")

    if not text.strip():
        return jsonify({"error": "text field is required and cannot be empty"}), 400

    result = analyze_text(text)

    return jsonify({
        "channel": channel,
        "rule_engine": result.to_dict(),
        "ml_verdict": None,  # TODO: wire up once Member 2's classifier is ready
        "combined_verdict": result.verdict,  # currently == rule_engine verdict only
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
