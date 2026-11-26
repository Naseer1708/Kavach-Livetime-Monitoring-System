from pathlib import Path

import pandas as pd

DATA_PATH = Path("data/raw/ibtracs.csv")

if not DATA_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

print("Loading selected cyclone fields...")

columns = [
    "SID",
    "SEASON",
    "BASIN",
    "NAME",
    "ISO_TIME",
    "NATURE",
    "LAT",
    "LON",
    "USA_WIND",
    "WMO_WIND",
    "USA_PRES",
    "WMO_PRES",
    "STORM_SPEED",
    "STORM_DIR",
]

# IBTrACS contains a units row immediately below the header.
df = pd.read_csv(
    DATA_PATH,
    usecols=columns,
    skiprows=[1],
    low_memory=False,
)

print("\n" + "=" * 60)
print("1. DATASET OVERVIEW")
print("=" * 60)

print(f"Rows: {len(df):,}")
print(f"Columns: {len(df.columns)}")
print(f"Unique storms: {df['SID'].nunique():,}")

df["ISO_TIME"] = pd.to_datetime(
    df["ISO_TIME"],
    errors="coerce",
)

numeric_columns = [
    "LAT",
    "LON",
    "USA_WIND",
    "WMO_WIND",
    "USA_PRES",
    "WMO_PRES",
    "STORM_SPEED",
    "STORM_DIR",
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

print("\n" + "=" * 60)
print("2. DATE RANGE")
print("=" * 60)

print("First observation:", df["ISO_TIME"].min())
print("Last observation:", df["ISO_TIME"].max())

print("\n" + "=" * 60)
print("3. MISSING VALUES")
print("=" * 60)

missing = df.isna().sum().sort_values(ascending=False)

print(
    pd.DataFrame({
        "missing_count": missing,
        "missing_percent": (missing / len(df) * 100).round(2),
    }).to_string()
)

print("\n" + "=" * 60)
print("4. OBSERVATION FREQUENCIES")
print("=" * 60)

print(
    df["ISO_TIME"]
    .diff()
    .dropna()
    .value_counts()
    .head(10)
    .to_string()
)

print("\n" + "=" * 60)
print("5. BASIN DISTRIBUTION")
print("=" * 60)

print(df["BASIN"].value_counts(dropna=False).to_string())

print("\n" + "=" * 60)
print("6. SAMPLE OBSERVATIONS")
print("=" * 60)

print(
    df[
        [
            "SID",
            "NAME",
            "ISO_TIME",
            "LAT",
            "LON",
            "USA_WIND",
            "WMO_WIND",
        ]
    ]
    .head(10)
    .to_string(index=False)
)

print("\nInspection complete.")