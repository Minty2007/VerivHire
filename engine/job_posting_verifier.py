"""
VerivHire — Job Posting Verification Module
=============================================
Separate from the message-scam detector (detection_engine.py), this module
checks a JOB/INTERNSHIP POSTING itself (not a chat message) for authenticity
signals: vague descriptions, unrealistic salary claims, missing company
information, and duplicate-listing patterns.

STATUS: Partial prototype. Duplicate-listing detection requires a stored
history of postings to compare against (currently an in-memory list —
will move to the shared DB once Member 1's schema work is integrated).
Salary-reasonableness check uses a hardcoded rough range per role keyword
as a placeholder; a real version would pull comparison data the way
JobScamScore does (Glassdoor/LinkedIn Salary equivalents) — flagged as a
TODO since that needs an external data source not yet wired up.
"""

import re
from dataclasses import dataclass
from typing import List, Optional


# Rough placeholder salary bands (monthly, INR) per role keyword.
# TODO: replace with a real reference dataset once available — this is
# only enough to catch obviously unrealistic postings for the TRL 3 demo.
ROLE_SALARY_BANDS = {
    "data entry": (5000, 15000),
    "software": (15000, 60000),
    "marketing": (8000, 25000),
    "content writer": (8000, 20000),
    "graphic design": (8000, 25000),
}

VAGUE_DESCRIPTION_PHRASES = [
    r"\bflexible\s+hours\b.{0,20}\bhigh\s+income\b",
    r"\bno\s+specific\s+(skills?|qualifications?)\s+required\b",
    r"\bbe\s+your\s+own\s+boss\b",
    r"\bunlimited\s+earning\s+potential\b",
]

MISSING_INFO_INDICATORS = [
    "company_website_missing",
    "physical_address_missing",
    "registration_number_missing",
]


@dataclass
class PostingVerificationResult:
    posting_text: str
    risk_score: int
    verdict: str
    flags: List[str]
    notes: List[str]


def _extract_role_keyword(text: str) -> Optional[str]:
    text_lower = text.lower()
    for role in ROLE_SALARY_BANDS:
        if role in text_lower:
            return role
    return None


def _check_salary_reasonableness(text: str) -> Optional[str]:
    """Returns a flag string if a monthly salary figure looks unrealistic
    for the detected role, else None. Placeholder logic — see module TODO."""
    role = _extract_role_keyword(text)
    if not role:
        return None

    amounts = re.findall(r"(?:₹|rs\.?|inr)\s?(\d{4,7})", text, re.IGNORECASE)
    if not amounts:
        return None

    low, high = ROLE_SALARY_BANDS[role]
    for amt_str in amounts:
        amt = int(amt_str)
        if amt > high * 3:
            return f"unrealistic_salary_for_role ({role}: claimed {amt}, expected {low}-{high})"
    return None


def _check_vague_description(text: str) -> List[str]:
    flags = []
    for pattern in VAGUE_DESCRIPTION_PHRASES:
        if re.search(pattern, text, re.IGNORECASE):
            flags.append("vague_description_phrase")
            break  # one flag is enough, don't stack duplicates
    return flags


def _check_missing_company_info(text: str) -> List[str]:
    """Very simple heuristic: does the posting mention a website, address,
    or any registration/CIN-style identifier? Missing all three is a flag.
    This is intentionally conservative for TRL 3 — a real version would
    cross-check against a company registry (out of scope per project doc)."""
    flags = []
    has_website = bool(re.search(r"\bwww\.|https?://|\.com\b", text, re.IGNORECASE))
    has_address = bool(re.search(r"\b(street|road|floor|building|sector|block)\b", text, re.IGNORECASE))
    has_reg_number = bool(re.search(r"\b(CIN|GSTIN|registration\s*no\.?)\b", text, re.IGNORECASE))

    if not (has_website or has_address or has_reg_number):
        flags.append("missing_company_identifying_info")
    return flags


class DuplicateListingTracker:
    """
    In-memory duplicate-posting tracker (placeholder for the DB-backed
    version). Stores a simple normalized fingerprint of postings seen so
    far and flags near-identical repeats — a common indicator of
    copy-paste scam postings distributed across many fake company names.
    """

    def __init__(self):
        self._seen_fingerprints = set()

    @staticmethod
    def _fingerprint(text: str) -> str:
        normalized = re.sub(r"\s+", " ", text.lower()).strip()
        normalized = re.sub(r"\b(acme|xyz|abc)\s*(corp|inc|pvt\.?\s*ltd)\b", "[COMPANY]", normalized)
        normalized = re.sub(r"\d+", "#", normalized)
        return normalized[:200]  # first 200 chars is enough for a rough fingerprint

    def check_and_register(self, text: str) -> bool:
        """Returns True if this posting looks like a near-duplicate of one
        already seen, and registers the new fingerprint either way."""
        fp = self._fingerprint(text)
        is_duplicate = fp in self._seen_fingerprints
        self._seen_fingerprints.add(fp)
        return is_duplicate


# Module-level tracker instance for the prototype/demo.
# TODO: replace with DB-backed storage (Member 1's schema) before integration.
_duplicate_tracker = DuplicateListingTracker()


def verify_posting(text: str) -> PostingVerificationResult:
    if not text or not text.strip():
        return PostingVerificationResult(text, 0, "SAFE", [], ["Empty input."])

    flags: List[str] = []
    notes: List[str] = []
    score = 0

    salary_flag = _check_salary_reasonableness(text)
    if salary_flag:
        flags.append(salary_flag)
        score += 25

    vague_flags = _check_vague_description(text)
    flags.extend(vague_flags)
    score += 15 * len(vague_flags)

    missing_info_flags = _check_missing_company_info(text)
    flags.extend(missing_info_flags)
    score += 20 * len(missing_info_flags)

    if _duplicate_tracker.check_and_register(text):
        flags.append("duplicate_or_near_duplicate_posting")
        score += 20
        notes.append("This posting closely matches one seen earlier in this session.")

    score = min(score, 100)
    if score >= 55:
        verdict = "LIKELY_FAKE_POSTING"
    elif score >= 25:
        verdict = "SUSPICIOUS_POSTING"
    else:
        verdict = "LOOKS_LEGITIMATE"

    return PostingVerificationResult(
        posting_text=text,
        risk_score=score,
        verdict=verdict,
        flags=flags,
        notes=notes,
    )


if __name__ == "__main__":
    postings = [
        "Data Entry job, work from anywhere, flexible hours high income, "
        "earn Rs 80000 per month guaranteed, no specific skills required.",

        "Software Developer role at TechNova Pvt Ltd, www.technova.example.com, "
        "based at 4th Floor, Tech Park, Bengaluru. CIN: U72900KA2019PTC123456. "
        "Salary range Rs 25000-35000/month depending on experience.",
    ]
    for i, p in enumerate(postings, 1):
        result = verify_posting(p)
        print(f"\n--- Posting {i} ---")
        print(f"Verdict: {result.verdict} (score: {result.risk_score})")
        print(f"Flags: {result.flags}")
        if result.notes:
            print(f"Notes: {result.notes}")
