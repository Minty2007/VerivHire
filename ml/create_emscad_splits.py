
import pandas as pd

from pathlib import Path
from sklearn.model_selection import StratifiedGroupKFold


# ==========================================
# VERIVHIRE - LEAKAGE-RESISTANT DATA SPLIT
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    BASE_DIR / "data" / "processed" / "emscad_clean.csv"
)

OUTPUT_DIR = (
    BASE_DIR / "data" / "processed" / "splits"
)

TRAIN_PATH = OUTPUT_DIR / "train.csv"
TEST_PATH = OUTPUT_DIR / "test.csv"

RANDOM_STATE = 42
N_SPLITS = 5


def create_splits():

    print("\n========== EMSCAD DATA SPLITTING ==========")

    if not INPUT_PATH.exists():
        raise FileNotFoundError(INPUT_PATH)

    df = pd.read_csv(INPUT_PATH)

    required_columns = [
        "job_id",
        "text",
        "label",
        "fraudulent"
    ]

    if not all(column in df.columns for column in required_columns):
        raise ValueError("Required columns are missing.")

    if df[required_columns].isnull().any().any():
        raise ValueError("Missing values detected.")

    # Normalise text to identify identical postings
    normalised_text = (
        df["text"]
        .astype(str)
        .str.lower()
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    # Every identical text receives the same group ID
    groups = pd.factorize(normalised_text)[0]

    # Check whether identical text has conflicting labels
    group_label_counts = (
        pd.DataFrame({
            "group": groups,
            "label": df["label"]
        })
        .groupby("group")["label"]
        .nunique()
    )

    if (group_label_counts > 1).any():
        raise ValueError(
            "Conflicting labels found within duplicate groups."
        )

    # Stratified group-aware splitting
    splitter = StratifiedGroupKFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=RANDOM_STATE
    )

    train_indices, test_indices = next(
        splitter.split(
            X=df["text"],
            y=df["fraudulent"],
            groups=groups
        )
    )

    train_df = df.iloc[train_indices].copy()
    test_df = df.iloc[test_indices].copy()

    # Verify no exact-text leakage
    train_texts = set(
        train_df["text"].str.lower().str.strip()
    )

    test_texts = set(
        test_df["text"].str.lower().str.strip()
    )

    overlap = train_texts.intersection(test_texts)

    if overlap:
        raise RuntimeError(
            "Data leakage detected between train and test!"
        )

    # Report results
    print("\nOriginal dataset:", len(df))

    print("\nTraining records:", len(train_df))
    print("Testing records:", len(test_df))

    print("\nTraining distribution:")
    print(train_df["label"].value_counts())

    print("\nTesting distribution:")
    print(test_df["label"].value_counts())

    print("\nTraining percentages:")
    print(
        train_df["label"]
        .value_counts(normalize=True)
        .mul(100)
        .round(2)
    )

    print("\nTesting percentages:")
    print(
        test_df["label"]
        .value_counts(normalize=True)
        .mul(100)
        .round(2)
    )

    print("\nExact-text overlap:", len(overlap))

    print(
        "Unique training groups:",
        train_df["text"].nunique()
    )

    print(
        "Unique testing groups:",
        test_df["text"].nunique()
    )

    # Save datasets
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    train_df.to_csv(TRAIN_PATH, index=False)
    test_df.to_csv(TEST_PATH, index=False)

    print("\nTraining dataset saved:")
    print(TRAIN_PATH)

    print("\nTesting dataset saved:")
    print(TEST_PATH)

    print("\n========== SPLITTING COMPLETE ==========")

    print("\nLeakage check: PASSED")


if __name__ == "__main__":
    create_splits()
