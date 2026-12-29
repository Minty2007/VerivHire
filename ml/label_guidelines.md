# VerivHire – Dataset Labelling Guidelines

## 1. Objective

These guidelines define how job and internship-related messages are classified for training the VerivHire machine learning model.

The dataset uses three classification categories:

- SAFE
- SUSPICIOUS
- LIKELY_SCAM

The purpose is to distinguish ordinary recruitment communication from potentially fraudulent recruitment attempts.

## 2. SAFE

A message should be classified as SAFE when it contains ordinary recruitment or employment communication without significant fraud indicators.

Examples:
- Interview scheduling.
- Application acknowledgements.
- Internship offer communications.
- Joining instructions.
- Stipend notifications.

Important: A SAFE classification indicates that the message contains no significant indicators of fraud based on the available evidence. It does not independently authenticate the sender or company.

## 3. SUSPICIOUS

A message should be classified as SUSPICIOUS when it contains unusual recruitment conditions or insufficient information to confidently establish its legitimacy.

Examples:
- Unrealistically high salary promises.
- Vague descriptions of job responsibilities.
- Unverified recruitment contacts.
- Unusual requests for personal information.
- Pressure to respond without sufficient context.
- Inconsistent company or recruitment details.

Suspicious indicators should not automatically be treated as proof of fraud.

## 4. LIKELY_SCAM

A message should be classified as LIKELY_SCAM when there is strong evidence of fraudulent recruitment activity.

Examples:
- Upfront registration fees to secure an internship.
- Payment demands to release an offer letter.
- Security deposits required to activate employment.
- Requests for sensitive banking credentials under deceptive pretences.
- Recruitment offers involving clear financial deception.

## 5. Labelling principles

1. Evaluate the complete message rather than isolated keywords.
2. Do not classify every message mentioning money as fraudulent.
3. Do not assume a message is legitimate merely because it mentions a recognised company.
4. Consider the context and combination of warning indicators.
5. Mark ambiguous examples for manual review.
6. Never fabricate source references.
7. Record whether an example is public, synthetic or otherwise sourced.
8. Avoid duplicate and near-duplicate messages across dataset splits.

## 6. Dataset provenance

Every message must have a documented source type.

Accepted source types:

- public: Publicly available examples with a traceable reference.
- synthetic: Artificially constructed examples used for supplementary training or testing.

Synthetic messages must never be presented as genuine reported scams.

## 7. Dataset evaluation

The dataset should be separated into training, validation and testing subsets.

Related or near-duplicate messages must not appear across different subsets.

Evaluation should report:

- Accuracy
- Precision
- Recall
- F1-score
- Confusion matrix

Macro F1-score should be considered when comparing the three classification categories.

## 8. Limitations

The classifier identifies patterns associated with potentially fraudulent recruitment messages.

It does not independently verify:
- Company registration.
- Sender identity.
- Website authenticity.
- Actual job availability.
- Legal legitimacy of an employment offer.

Predictions should be treated as risk assessments rather than definitive legal or factual determinations.