
import pandas as pd
from pathlib import Path

# ==========================================
# VERIVHIRE - EMSCAD DATASET INSPECTION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = BASE_DIR / "data" / "raw" / "fake_job_postings.csv"


def inspect_dataset():

    print("\n========== EMSCAD DATASET INSPECTION ==========")

    if not DATASET_PATH.exists():
        print("\nERROR: Dataset file not found.")
        print("Expected location:", DATASET_PATH)
        return

    df = pd.read_csv(DATASET_PATH)

    print("\nDataset shape:")
    print(df.shape)

    print("\nColumns:")
    for column in df.columns:
        print("-", column)

    print("\nData types:")
    print(df.dtypes)

    print("\nFirst five records:")
    print(df.head())

    print("\nTarget distribution:")
    print(df["fraudulent"].value_counts())

    print("\nTarget percentages:")
    print(
        df["fraudulent"]
        .value_counts(normalize=True)
        .mul(100)
        .round(2)
    )

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nMissing value percentages:")
    print(
        df.isnull()
        .mean()
        .mul(100)
        .round(2)
    )

    print("\nDuplicate complete rows:")
    print(df.duplicated().sum())

    print("\nDuplicate job IDs:")
    print(df["job_id"].duplicated().sum())

    print("\nEmpty descriptions:")
    print(
        df["description"]
        .fillna("")
        .astype(str)
        .str.strip()
        .eq("")
        .sum()
    )

    print("\nFraudulent posting examples:")

    examples = df[df["fraudulent"] == 1][
        ["title", "location", "description"]
    ].head(5)

    for _, row in examples.iterrows():

        print("\nTitle:", row["title"])
        print("Location:", row["location"])
        print("Description:", str(row["description"])[:300])

        print("-" * 70)

    print("\n========== INSPECTION COMPLETE ==========")


if __name__ == "__main__":
    inspect_dataset()
