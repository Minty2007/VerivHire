# VerivHire — Prototype Codebase (Partial Build)

A Multi-Channel Intelligent Framework for Detecting Fraudulent Internship
and Job Offers. This repository contains the **early build** of the
system described in the project proposal and roadmap — approximately the
Weeks 1–14 portion of the 24-week (6-month) plan.

**This is an honest partial submission.** Everything listed under "What's
built" below is functional and tested. Everything under "What's not built
yet" is real, scoped, remaining work — not vague future intentions.

---

## What's built (functional, tested)

| Component | File | Status |
|---|---|---|
| Rule-based scam detection engine | `engine/detection_engine.py` | Working — 13 patterns across 5 categories, tested on sample data |
| Job posting verification module | `engine/job_posting_verifier.py` | Working — salary-reasonableness, vague-description, missing-info, and duplicate-listing checks |
| Sample labelled dataset | `data/sample_labelled_dataset.csv` | 15 rows (starter set, to be expanded to several hundred) |
| Evaluation script | `tests/evaluate_engine.py` | Working — computes accuracy/precision/recall against the CSV |
| Backend API | `api/app.py` | Working locally — `/check-message` and `/check-posting` endpoints, tested with curl |
| Chrome extension scaffold | `extension/` | Working — right-click "Check with VerivHire" on selected text, popup shows verdict, badge icon updates |

### How to run what's here

**1. Backend API:**
```bash
pip install -r requirements.txt
python run_server.py
# Server runs at http://localhost:5000
```

**2. Test the rule engine directly:**
```bash
python engine/detection_engine.py
python engine/job_posting_verifier.py
```

**3. Run the evaluation script:**
```bash
python tests/evaluate_engine.py
```

**4. Load the Chrome extension:**
- Go to `chrome://extensions`, enable Developer Mode
- Click "Load unpacked", select the `extension/` folder
- Make sure the backend (`run_server.py`) is running locally first
- Select any text on a webpage, right-click → "Check with VerivHire"

---

## What's NOT built yet (remaining, scoped work)

| Component | Roadmap phase | Why it's not here |
|---|---|---|
| ML text classifier (Naive Bayes / Logistic Regression) | Weeks 10–16, Member 2 | Needs the full labelled dataset (hundreds of examples) first — the 15-row sample here is enough to test the *pipeline*, not enough to train a real classifier |
| Full labelled dataset | Weeks 1–6, Member 2 | Only a 15-row starter set exists; real dataset collection (scam forums, student reports) is ongoing |
| Telegram bot | Weeks 10–16, Member 3 | Not started — `/check-message` endpoint is ready for it to call once built |
| WhatsApp sandbox integration (Twilio) | Weeks 10–16, Member 3 | Not started — same backend endpoint is ready for it |
| Backend deployment (currently localhost only) | Weeks 14–20, Member 1 | Runs locally only; needs hosting (Render/Railway free tier per project doc) before the extension/bots can use it from outside the developer's machine |
| Company registry cross-checks for job verification | Explicitly out of scope for TRL 3 | Documented as deferred in the project proposal |
| Duplicate-listing detection backed by a real database | Weeks 10–14, Member 1 | Currently an in-memory list that resets each server restart — needs the DB schema from Member 1's DBMS work |

---

## Honest completion estimate

Roughly **20–30% of the full 24-week plan**, concentrated in:
- 100% of the rule-based detection engine (Weeks 6–10 target)
- 100% of the job posting verification module's core logic (Weeks 10–14 target — DB-backed duplicate tracking still pending)
- A working backend API ahead of schedule (originally Weeks 14–20)
- A working Chrome extension scaffold ahead of schedule (originally Weeks 5–10, right-click flow specifically)
- 0% of the ML classifier (Weeks 10–16 — blocked on dataset size)
- 0% of the Telegram/WhatsApp bots (Weeks 10–16)
- 0% of deployment (Weeks 20–24)

## Known limitations of what IS built

- Rule engine patterns are a starting set from the literature survey, not yet tuned against a large real dataset — expect both false positives and false negatives on messages outside the style of the 15 samples included here.
- Job posting salary bands (`ROLE_SALARY_BANDS` in `job_posting_verifier.py`) are rough placeholders, not sourced from real salary data.
- Duplicate-listing detection is in-memory and resets on server restart.
- The Chrome extension's `API_BASE_URL` is hardcoded to `localhost:5000` — must be updated once the backend is deployed.
- No authentication/rate-limiting on the API — fine for a local prototype, not for public deployment.
