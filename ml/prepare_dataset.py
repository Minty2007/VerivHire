
import pandas as pd
from pathlib import Path

# ==========================================
# VERIVHIRE DATASET PREPARATION AND VALIDATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "data" / "verivhire_dataset.csv"

REQUIRED_COLUMNS = [
    "message_id",
    "text",
    "label",
    "channel",
    "source_type",
    "source_reference"
]

VALID_LABELS = {
    "SAFE",
    "SUSPICIOUS",
    "LIKELY_SCAM"
}

VALID_CHANNELS = {
    "email",
    "whatsapp",
    "telegram",
    "other"
}

VALID_SOURCE_TYPES = {
    "public",
    "synthetic",
    "other"
}


def create_dataset_template():

    DATASET_PATH.parent.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(columns=REQUIRED_COLUMNS)

    df.to_csv(DATASET_PATH, index=False)

    print("\nNew dataset template created:")
    print(DATASET_PATH)

    print("\nColumns:")
    print(REQUIRED_COLUMNS)


def validate_dataset():

    print("\n========== VERIVHIRE DATASET VALIDATION ==========")

    if not DATASET_PATH.exists():

        print("\nDataset does not exist.")
        create_dataset_template()

        print("\nAdd labelled messages to the CSV and run this script again.")
        return

    try:
        df = pd.read_csv(DATASET_PATH)

    except Exception as error:
        print("\nCould not read dataset:")
        print(error)
        return

    if list(df.columns) != REQUIRED_COLUMNS:

        print("\nERROR: Dataset columns do not match the required schema.")

        print("\nExpected:")
        print(REQUIRED_COLUMNS)

        print("\nFound:")
        print(df.columns.tolist())

        return

    print("\nTotal messages:", len(df))

    if df.empty:
        print("\nDataset is currently empty.")
        print("Add labelled messages before continuing.")
        return

    # Check missing values
    print("\nMissing values:")

    print(df.isnull().sum())

    # Check empty fields
    print("\nEmpty fields:")

    for column in REQUIRED_COLUMNS:

        empty_count = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
            .eq("")
            .sum()
        )

        print(f"{column}: {empty_count}")

    # Check labels
    print("\nLabel distribution:")

    print(df["label"].value_counts(dropna=False))

    invalid_labels = (
        set(df["label"].dropna().astype(str).str.strip().str.upper())
        - VALID_LABELS
    )

    if invalid_labels:
        print("\nInvalid labels:", invalid_labels)

    else:
        print("\nAll labels are valid.")

    # Check channels
    print("\nChannel distribution:")

    print(df["channel"].value_counts(dropna=False))

    invalid_channels = (
        set(df["channel"].dropna().astype(str).str.strip().str.lower())
        - VALID_CHANNELS
    )

    if invalid_channels:
        print("\nInvalid channels:", invalid_channels)

    else:
        print("\nAll channels are valid.")

    # Check source types
    print("\nSource type distribution:")

    print(df["source_type"].value_counts(dropna=False))

    invalid_sources = (
        set(df["source_type"].dropna().astype(str).str.strip().str.lower())
        - VALID_SOURCE_TYPES
    )

    if invalid_sources:
        print("\nInvalid source types:", invalid_sources)

    else:
        print("\nAll source types are valid.")

    # Check duplicate IDs
    duplicate_ids = df["message_id"].duplicated().sum()

    print("\nDuplicate message IDs:", duplicate_ids)

    # Check duplicate text
    normalised_text = (
        df["text"]
        .fillna("")
        .astype(str)
        .str.lower()
        .str.strip()
    )

    duplicate_messages = normalised_text.duplicated().sum()

    print("Duplicate messages:", duplicate_messages)

    # Check missing source references
    missing_references = (
        df["source_reference"]
        .fillna("")
        .astype(str)
        .str.strip()
        .eq("")
        .sum()
    )

    print("Missing source references:", missing_references)

    # Class balance
    print("\n========== CLASS DISTRIBUTION ==========")

    for label in sorted(VALID_LABELS):

        count = (
            df["label"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.upper()
            .eq(label)
            .sum()
        )

        print(f"{label}: {count}")

    print("\n========== VALIDATION COMPLETE ==========")

    # Overall checks
    has_missing = df[REQUIRED_COLUMNS].isnull().any().any()

    has_empty = any(
        df[column]
        .fillna("")
        .astype(str)
        .str.strip()
        .eq("")
        .any()
        for column in REQUIRED_COLUMNS
    )

    has_invalid = bool(
        invalid_labels or invalid_channels or invalid_sources
    )

    has_duplicates = duplicate_ids > 0 or duplicate_messages > 0

    if has_missing or has_empty or has_invalid or has_duplicates:

        print("\nRESULT: DATASET NEEDS CORRECTIONS.")

    else:

        print("\nRESULT: BASIC DATASET VALIDATION PASSED.")

        print(
            "\nNote: Passing structural validation does not "
            "guarantee correct labels or authentic sources."
        )


if __name__ == "__main__":

    validate_dataset()
