
import re
import html
import pandas as pd

from pathlib import Path


# ==========================================
# VERIVHIRE - EMSCAD DATA PREPROCESSING
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_PATH = BASE_DIR / "data" / "raw" / "fake_job_postings.csv"

OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_PATH = OUTPUT_DIR / "emscad_clean.csv"


TEXT_COLUMNS = [
    "title",
    "company_profile",
    "description",
    "requirements",
    "benefits"
]


def clean_text(value):

    if pd.isna(value):
        return ""

    text = str(value)

    # Decode HTML entities
    text = html.unescape(text)

    # Remove HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # Remove excessive whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def prepare_dataset():

    print("\n========== EMSCAD PREPROCESSING ==========")

    if not RAW_PATH.exists():

        raise FileNotFoundError(
            f"Dataset not found: {RAW_PATH}"
        )

    df = pd.read_csv(RAW_PATH)

    print("\nOriginal records:", len(df))

    # Verify required columns
    required = TEXT_COLUMNS + ["job_id", "fraudulent"]

    missing_columns = [
        column for column in required
        if column not in df.columns
    ]

    if missing_columns:

        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Verify target values
    if df["fraudulent"].isnull().any():

        raise ValueError("Target column contains missing values.")

    if not set(df["fraudulent"].unique()).issubset({0, 1}):

        raise ValueError("Unexpected target values found.")

    # Clean individual text columns
    for column in TEXT_COLUMNS:

        df[column] = df[column].apply(clean_text)

    # Combine relevant textual information
    df["text"] = df[TEXT_COLUMNS].apply(
        lambda row: " ".join(
            f"{column}: {value}"
            for column, value in row.items()
            if value
        ),
        axis=1
    )

    # Keep only records with usable text
    before = len(df)

    df = df[df["text"].str.strip() != ""].copy()

    removed = before - len(df)

    print("\nRecords removed due to empty combined text:", removed)

    # Create a clean binary target
    df["label"] = df["fraudulent"].map({
        0: "LEGITIMATE",
        1: "FRAUDULENT"
    })

    # Keep relevant columns
    processed = df[
        [
            "job_id",
            "text",
            "label",
            "fraudulent"
        ]
    ].copy()

    # Check duplicate IDs
    print(
        "\nDuplicate job IDs:",
        processed["job_id"].duplicated().sum()
    )

    # Check duplicate combined text
    normalized = (
        processed["text"]
        .str.lower()
        .str.strip()
    )

    print(
        "Duplicate combined text:",
        normalized.duplicated().sum()
    )

    # Class distribution
    print("\nProcessed label distribution:")

    print(processed["label"].value_counts())

    print("\nProcessed class percentages:")

    print(
        processed["label"]
        .value_counts(normalize=True)
        .mul(100)
        .round(2)
    )

    # Save processed dataset
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    processed.to_csv(
        OUTPUT_PATH,
        index=False,
        encoding="utf-8"
    )

    print("\nProcessed dataset saved:")
    print(OUTPUT_PATH)

    print("\nFinal shape:", processed.shape)

    print("\nSample processed records:")

    for _, row in processed.head(3).iterrows():

        print("\nJob ID:", row["job_id"])
        print("Label:", row["label"])
        print("Text:", row["text"][:400])

        print("-" * 70)

    print("\n========== PREPROCESSING COMPLETE ==========")


if __name__ == "__main__":

    prepare_dataset()
