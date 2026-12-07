
import os
import re
import numpy as np
import pandas as pd

# ==========================================================
# CONFIGURATION
# ==========================================================

DATA_DIR = "data/raw"
REPORT_DIR = "reports"

os.makedirs(REPORT_DIR, exist_ok=True)


def main():

    files = [
        f for f in os.listdir(DATA_DIR)
        if f.lower().endswith(".csv")
    ]

    if not files:
        print("No CSV file found!")
        return

    file_path = os.path.join(DATA_DIR, files[0])

    print("=" * 65)
    print("       DETAILED MFL DATA PROFILING")
    print("=" * 65)

    df = pd.read_csv(file_path)

    print(f"\nFile: {files[0]}")
    print(f"Shape: {df.shape}")

    # ------------------------------------------------------
    # 1. Identify sensor channels
    # ------------------------------------------------------

    hall_cols = [
        c for c in df.columns
        if re.fullmatch(r"[FM]\d+H\d+", c)
    ]

    proximity_cols = [
        c for c in df.columns
        if re.fullmatch(r"[FM]\d+P\d+", c)
    ]

    print("\n1. SENSOR CHANNELS")
    print("Hall channels:", len(hall_cols))
    print("Proximity channels:", len(proximity_cols))

    # ------------------------------------------------------
    # 2. Generate column-wise profile
    # ------------------------------------------------------

    profile = pd.DataFrame({
        "column": df.columns,
        "dtype": df.dtypes.astype(str).values,
        "missing_count": df.isna().sum().values,
        "missing_percent": (
            df.isna().mean().values * 100
        ),
        "zero_count": [
            (df[c] == 0).sum()
            if pd.api.types.is_numeric_dtype(df[c])
            else np.nan
            for c in df.columns
        ],
        "zero_percent": [
            (df[c] == 0).mean() * 100
            if pd.api.types.is_numeric_dtype(df[c])
            else np.nan
            for c in df.columns
        ],
        "unique_values": df.nunique().values,
        "minimum": df.min(numeric_only=False).values
        if False else [
            df[c].min() if pd.api.types.is_numeric_dtype(df[c])
            else None for c in df.columns
        ],
        "maximum": [
            df[c].max() if pd.api.types.is_numeric_dtype(df[c])
            else None for c in df.columns
        ],
        "mean": [
            df[c].mean() if pd.api.types.is_numeric_dtype(df[c])
            else np.nan for c in df.columns
        ],
        "std": [
            df[c].std() if pd.api.types.is_numeric_dtype(df[c])
            else np.nan for c in df.columns
        ]
    })

    profile.to_csv(
        os.path.join(REPORT_DIR, "mfl_data_profile.csv"),
        index=False
    )

    print("\n2. CONSTANT COLUMNS")

    constant_cols = [
        c for c in df.columns
        if df[c].nunique(dropna=False) <= 1
    ]

    print(constant_cols if constant_cols else "None")

    # ------------------------------------------------------
    # 3. Sensor zero-value analysis
    # ------------------------------------------------------

    sensor_cols = hall_cols + proximity_cols

    sensor_quality = pd.DataFrame({
        "sensor": sensor_cols,
        "zero_count": [
            (df[c] == 0).sum() for c in sensor_cols
        ],
        "zero_percent": [
            (df[c] == 0).mean() * 100
            for c in sensor_cols
        ],
        "minimum": [
            df[c].min() for c in sensor_cols
        ],
        "maximum": [
            df[c].max() for c in sensor_cols
        ],
        "mean": [
            df[c].mean() for c in sensor_cols
        ],
        "std": [
            df[c].std() for c in sensor_cols
        ]
    })

    sensor_quality.to_csv(
        os.path.join(REPORT_DIR, "sensor_quality.csv"),
        index=False
    )

    print("\n3. SENSORS WITH ZERO VALUES")

    print(
        sensor_quality[
            sensor_quality["zero_count"] > 0
        ].to_string(index=False)
    )

    # ------------------------------------------------------
    # 4. Pipeline distance analysis
    # ------------------------------------------------------

    print("\n4. ODOMETER ANALYSIS")

    for col in ["ODDO1", "ODDO2"]:
        if col in df.columns:

            values = df[col].dropna()

            print(f"\n{col}")
            print("First:", values.iloc[0])
            print("Last:", values.iloc[-1])
            print("Minimum:", values.min())
            print("Maximum:", values.max())
            print("Net change:", values.iloc[-1] - values.iloc[0])

            differences = values.diff().dropna()

            print("Negative increments:", (differences < 0).sum())
            print("Zero increments:", (differences == 0).sum())

    # ------------------------------------------------------
    # 5. Velocity analysis
    # ------------------------------------------------------

    if "VELOCITY" in df.columns:

        print("\n5. VELOCITY ANALYSIS")

        print("Minimum:", df["VELOCITY"].min())
        print("Maximum:", df["VELOCITY"].max())
        print("Mean:", df["VELOCITY"].mean())

        print("Negative readings:",
              (df["VELOCITY"] < 0).sum())

        print("Zero readings:",
              (df["VELOCITY"] == 0).sum())

    # ------------------------------------------------------
    # 6. Possible defect-label columns
    # ------------------------------------------------------

    label_keywords = [
        "defect", "anomaly", "corrosion",
        "metal_loss", "depth", "length",
        "width", "classification"
    ]

    possible_labels = [
        c for c in df.columns
        if any(k in c.lower() for k in label_keywords)
    ]

    print("\n6. POSSIBLE DEFECT LABEL COLUMNS")
    print(possible_labels if possible_labels else "No obvious label columns found.")

    # ------------------------------------------------------
    # 7. Final report
    # ------------------------------------------------------

    print("\n" + "=" * 65)
    print("DATA PROFILING COMPLETED")
    print("=" * 65)

    print("\nReports generated:")
    print("reports/mfl_data_profile.csv")
    print("reports/sensor_quality.csv")


if __name__ == "__main__":
    main()
