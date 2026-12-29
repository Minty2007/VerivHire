"""
VerivHire — Rule-Based Detection Engine
=========================================
This module implements the rule-based (non-ML) layer of the VerivHire
scam-detection system. It scores a piece of free text (a message copied
from WhatsApp, Telegram, email, etc., or a job/internship posting) against
a set of known scam indicators and returns a risk verdict.

This is the Phase 1 deliverable in the project roadmap (Weeks 6–10:
"Build the rule-based detection engine"). The ML classifier (Phase 2,
Weeks 10–16) is a separate, not-yet-built layer that will sit alongside
this engine and vote on the same input.

STATUS: Functional prototype. Pattern list is a starting set built from
the literature survey (upfront-fee scams, urgency tactics, vague roles,
informal-domain contact) and will be expanded as the labelled dataset
(Member 2's task) grows.
"""

import re
from dataclasses import dataclass, field
from typing import List


# ---------------------------------------------------------------------------
# 1. Pattern definitions
# ---------------------------------------------------------------------------
# Each pattern has: a regex, a human-readable red-flag label, a weight
# (how strongly it indicates a scam), and a category (used for reporting).
# Weights are on a 0-100 scale and are additive, capped at 100.

@dataclass
class ScamPattern:
    name: str
    regex: str
    weight: int
    category: str
    _compiled: re.Pattern = field(init=False, repr=False)

    def __post_init__(self):
        self._compiled = re.compile(self.regex, re.IGNORECASE)

    def matches(self, text: str) -> bool:
        return self._compiled.search(text) is not None


SCAM_PATTERNS: List[ScamPattern] = [
    # --- Upfront payment / fee requests -----------------------------------
    ScamPattern(
        "upfront_fee_request",
        r"\b(registration|security|processing|verification|token)\s*(fee|amount|charge|deposit)\b",
        weight=30,
        category="payment_request",
    ),
    ScamPattern(
        "pay_to_confirm",
        r"\bpay\b.{0,25}\b(confirm|secure|reserve|activate)\b",
        weight=25,
        category="payment_request",
    ),
    ScamPattern(
        "currency_amount_request",
        r"(₹|rs\.?|inr|\$)\s?\d{2,6}\b.{0,20}\b(fee|pay|send|transfer|deposit)\b",
        weight=20,
        category="payment_request",
    ),

    # --- Urgency / pressure tactics ----------------------------------------
    ScamPattern(
        "urgency_language",
        r"\b(urgent|immediately|within\s+\d+\s+hours?|limited\s+time|act\s+now|hurry|last\s+chance)\b",
        weight=15,
        category="urgency",
    ),
    ScamPattern(
        "congratulations_selection",
        r"\bcongratulations\b.{0,40}\b(selected|shortlisted|chosen)\b",
        weight=15,
        category="urgency",
    ),

    # --- Vague role / generic offer -----------------------------------------
    ScamPattern(
        "vague_work_from_home",
        r"\bwork\s*from\s*home\b.{0,30}\b(earn|salary|income)\b",
        weight=15,
        category="vague_role",
    ),
    ScamPattern(
        "unrealistic_pay",
        r"\bearn\b.{0,20}(₹|rs\.?|inr|\$)\s?\d{4,6}\b.{0,20}\b(day|daily|week)\b",
        weight=20,
        category="vague_role",
    ),
    ScamPattern(
        "no_experience_high_pay",
        r"\bno\s+experience\b.{0,30}\b(high|good)\s+(salary|pay|stipend)\b",
        weight=15,
        category="vague_role",
    ),

    # --- Informal / suspicious contact channel ------------------------------
    ScamPattern(
        "personal_gmail_hr",
        r"\bhr\b.{0,15}@(gmail|yahoo|outlook|hotmail)\.com",
        weight=20,
        category="contact_channel",
    ),
    ScamPattern(
        "whatsapp_only_contact",
        r"\b(contact|reach|message)\s+(us|me)\s+on\s+whatsapp\b",
        weight=10,
        category="contact_channel",
    ),
    ScamPattern(
        "telegram_group_link",
        r"\bt\.me/\S+",
        weight=15,
        category="contact_channel",
    ),

    # --- Fake documentation / portal cues ------------------------------------
    ScamPattern(
        "fake_offer_letter_mention",
        r"\b(offer\s+letter|certificate)\b.{0,20}\bafter\s+(payment|verification)\b",
        weight=25,
        category="fake_documentation",
    ),
    ScamPattern(
        "google_form_personal_data",
        r"\b(fill|submit)\b.{0,20}\bgoogle\s+form\b.{0,30}\b(bank|account|aadhar|pan)\b",
        weight=30,
        category="fake_documentation",
    ),
]


# ---------------------------------------------------------------------------
# 2. Verdict thresholds
# ---------------------------------------------------------------------------
# These thresholds are a starting point (not yet tuned against the labelled
# dataset — that calibration happens once Member 2's dataset is ready and
# is one of the open TODOs below).

VERDICT_THRESHOLDS = {
    "LIKELY_SCAM": 55,
    "SUSPICIOUS": 25,
    # anything below SUSPICIOUS threshold is SAFE
}


@dataclass
class DetectionResult:
    text: str
    risk_score: int
    verdict: str
    matched_flags: List[dict]

    def to_dict(self):
        return {
            "text": self.text,
            "risk_score": self.risk_score,
            "verdict": self.verdict,
            "matched_flags": self.matched_flags,
        }


def _score_to_verdict(score: int) -> str:
    if score >= VERDICT_THRESHOLDS["LIKELY_SCAM"]:
        return "LIKELY_SCAM"
    if score >= VERDICT_THRESHOLDS["SUSPICIOUS"]:
        return "SUSPICIOUS"
    return "SAFE"


def analyze_text(text: str) -> DetectionResult:
    """
    Run the rule-based engine on a single piece of text and return a
    DetectionResult with a risk score (0-100, capped), a verdict label,
    and the list of specific red flags that were matched.
    """
    if not text or not text.strip():
        return DetectionResult(text=text, risk_score=0, verdict="SAFE", matched_flags=[])

    matched_flags = []
    total_score = 0

    for pattern in SCAM_PATTERNS:
        if pattern.matches(text):
            matched_flags.append({
                "flag": pattern.name,
                "category": pattern.category,
                "weight": pattern.weight,
            })
            total_score += pattern.weight

    total_score = min(total_score, 100)
    verdict = _score_to_verdict(total_score)

    return DetectionResult(
        text=text,
        risk_score=total_score,
        verdict=verdict,
        matched_flags=matched_flags,
    )


# ---------------------------------------------------------------------------
# 3. Quick manual test when run directly
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    samples = [
        "Congratulations! You have been selected for a Data Entry Internship. "
        "Pay a registration fee of Rs 499 to confirm your seat. Contact us on WhatsApp only.",

        "We are pleased to offer you a Software Engineering Internship at Acme Corp. "
        "Please find attached the offer letter and reporting instructions. "
        "Contact hr@acmecorp.com for any queries.",

        "Work from home and earn Rs 15000 per day, no experience needed! "
        "Join our telegram group t.me/fastcash_jobs to start immediately.",
    ]

    for i, s in enumerate(samples, 1):
        result = analyze_text(s)
        print(f"\n--- Sample {i} ---")
        print(f"Text: {s[:80]}...")
        print(f"Risk score: {result.risk_score}")
        print(f"Verdict: {result.verdict}")
        print(f"Flags matched: {[f['flag'] for f in result.matched_flags]}")
