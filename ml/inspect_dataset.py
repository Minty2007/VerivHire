
import pandas as pd

DATASET_PATH = "data/sample_labelled_dataset.csv"

df = pd.read_csv(DATASET_PATH)

print("\n========== DATASET OVERVIEW ==========")

print("\nShape:")
print(df.shape)

print("\nColumns:")
print(df.columns.tolist())

print("\nFirst 5 records:")
print(df.head())

print("\nActual label distribution:")
print(df["label"].value_counts())

print("\nChannel distribution:")
print(df["channel"].value_counts())

print("\nUnique labels:")
print(df["label"].unique())

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate messages:")
print(df["text"].duplicated().sum())

print("\nDuplicate complete rows:")
print(df.duplicated().sum())

print("\nEmpty messages:")
print((df["text"].astype(str).str.strip() == "").sum())

print("\n========== DATASET INSPECTION COMPLETE ==========")

print("\n========== FULL MESSAGE REVIEW ==========")

for index, row in df.iterrows():
    print(f"\nMessage ID: {index + 1}")
    print(f"Channel: {row['channel']}")
    print(f"Existing label: {row['label']}")
    print(f"Message: {row['text']}")
    print("-" * 80)
