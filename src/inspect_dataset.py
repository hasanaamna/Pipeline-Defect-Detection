
import os
import pandas as pd

# =====================================================
# CONFIGURATION
# =====================================================

DATA_DIR = os.path.join("data", "raw")


def inspect_csv(file_path):

    print("\n" + "=" * 70)
    print("FILE:", os.path.basename(file_path))
    print("=" * 70)

    try:
        # Read only first 10,000 rows initially
        df = pd.read_csv(file_path, nrows=10000)

        print("\n1. DATASET SHAPE")
        print("Rows inspected:", len(df))
        print("Columns:", len(df.columns))

        print("\n2. COLUMN NAMES")
        for i, col in enumerate(df.columns, 1):
            print(f"{i}. {col}")

        print("\n3. DATA TYPES")
        print(df.dtypes.to_string())

        print("\n4. FIRST 5 ROWS")
        print(df.head().to_string())

        print("\n5. MISSING VALUES")
        missing = df.isnull().sum()
        print(missing[missing > 0].to_string()
              if missing.any() else "No missing values found.")

        print("\n6. DUPLICATE ROWS")
        print("Duplicates:", df.duplicated().sum())

        print("\n7. NUMERICAL STATISTICS")
        print(df.describe().to_string())

        print("\n8. FILE SIZE")
        size_mb = os.path.getsize(file_path) / (1024 ** 2)
        print(f"{size_mb:.2f} MB")

    except Exception as e:
        print("ERROR:", str(e))


def main():

    print("=" * 70)
    print("       PIPELINE DEFECT DETECTION")
    print("              DATA INSPECTION")
    print("=" * 70)

    if not os.path.exists(DATA_DIR):
        print("Raw data directory not found!")
        return

    files = [
        f for f in os.listdir(DATA_DIR)
        if f.lower().endswith(".csv")
    ]

    if not files:
        print("No CSV files found in data/raw/")
        print("Please add an MFL CSV file.")
        return

    print(f"\nTotal CSV files found: {len(files)}")

    for file in files:
        file_path = os.path.join(DATA_DIR, file)
        inspect_csv(file_path)

    print("\nDATA INSPECTION COMPLETED.")


if __name__ == "__main__":
    main()
