
import pandas as pd

from pathlib import Path


# ==========================================
# VERIVHIRE - EMSCAD DUPLICATE AUDIT
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = (
    BASE_DIR / "data" / "processed" / "emscad_clean.csv"
)

REPORT_DIR = BASE_DIR / "data" / "processed"


def audit_duplicates():

    print("\n========== EMSCAD DUPLICATE AUDIT ==========")

    if not DATASET_PATH.exists():
        raise FileNotFoundError(DATASET_PATH)

    df = pd.read_csv(DATASET_PATH)

    # Normalise text for exact duplicate comparison
    df["normalised_text"] = (
        df["text"]
        .fillna("")
        .astype(str)
        .str.lower()
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    # Find all duplicate text groups
    counts = df["normalised_text"].value_counts()

    duplicate_texts = counts[counts > 1].index

    duplicates = df[
        df["normalised_text"].isin(duplicate_texts)
    ].copy()

    groups = (
        duplicates.groupby("normalised_text")
        .agg(
            occurrences=("job_id", "count"),
            unique_labels=("label", "nunique"),
            labels=("label", lambda x: ", ".join(sorted(set(x)))),
            job_ids=("job_id", lambda x: ", ".join(map(str, x)))
        )
        .reset_index()
    )

    # Identify conflicting labels
    conflicts = groups[groups["unique_labels"] > 1]

    # Identify duplicate groups with consistent labels
    consistent = groups[groups["unique_labels"] == 1]

    print("\nTotal records:", len(df))

    print("\nRecords belonging to duplicate groups:", len(duplicates))

    print("\nNumber of duplicate text groups:", len(groups))

    print("\nDuplicate groups with consistent labels:", len(consistent))

    print("\nDuplicate groups with conflicting labels:", len(conflicts))

    print("\nLabel distribution within duplicate records:")

    print(duplicates["label"].value_counts())

    print("\nDuplicate records by label combination:")

    print(groups["labels"].value_counts())

    if not conflicts.empty:

        print("\n========== CONFLICTING LABEL EXAMPLES ==========")

        for _, row in conflicts.head(10).iterrows():

            print("\nJob IDs:", row["job_ids"])
            print("Labels:", row["labels"])
            print("Occurrences:", row["occurrences"])
            print("Text:", row["normalised_text"][:400])

            print("-" * 70)

    # Save audit reports
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    groups.drop(columns=["normalised_text"]).to_csv(
        REPORT_DIR / "emscad_duplicate_groups.csv",
        index=False
    )

    duplicates.drop(columns=["normalised_text"]).to_csv(
        REPORT_DIR / "emscad_duplicate_records.csv",
        index=False
    )

    conflicts.drop(columns=["normalised_text"]).to_csv(
        REPORT_DIR / "emscad_label_conflicts.csv",
        index=False
    )

    print("\n========== REPORTS GENERATED ==========")

    print("Duplicate groups:")
    print(REPORT_DIR / "emscad_duplicate_groups.csv")

    print("\nDuplicate records:")
    print(REPORT_DIR / "emscad_duplicate_records.csv")

    print("\nConflicting labels:")
    print(REPORT_DIR / "emscad_label_conflicts.csv")

    print("\n========== AUDIT COMPLETE ==========")


if __name__ == "__main__":
    audit_duplicates()
