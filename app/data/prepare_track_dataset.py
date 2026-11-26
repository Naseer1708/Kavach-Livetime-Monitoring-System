from pathlib import Path

import numpy as np
import pandas as pd

RAW_PATH = Path("data/raw/ibtracs.csv")
OUTPUT_PATH = Path("data/processed/track_6h.csv")

# Maximum time between the previous and current observations.
HISTORY_HOURS = 3

# Predict the storm position exactly six hours after the current observation.
FORECAST_HOURS = 6


def load_data():
    if not RAW_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {RAW_PATH}"
        )

    columns = [
        "SID",
        "SEASON",
        "ISO_TIME",
        "LAT",
        "LON",
        "USA_WIND",
        "WMO_WIND",
        "STORM_SPEED",
        "STORM_DIR",
    ]

    df = pd.read_csv(
        RAW_PATH,
        usecols=columns,
        skiprows=[1],
        low_memory=False,
    )

    df["ISO_TIME"] = pd.to_datetime(
        df["ISO_TIME"],
        errors="coerce",
    )

    numeric_columns = [
        "LAT",
        "LON",
        "USA_WIND",
        "WMO_WIND",
        "STORM_SPEED",
        "STORM_DIR",
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    # Reject unusable observations.
    df = df.dropna(
        subset=["SID", "ISO_TIME", "LAT", "LON"]
    )

    df = df[
        df["LAT"].between(-90, 90)
        & df["LON"].between(-180, 180)
    ].copy()

    # Use USA wind when available; otherwise use WMO wind.
    df["WIND_KT"] = df["USA_WIND"].combine_first(
        df["WMO_WIND"]
    )

    # Remove duplicate timestamps within each storm.
    # Keep the last row if duplicates exist.
    df = (
        df.sort_values(["SID", "ISO_TIME"])
        .drop_duplicates(
            subset=["SID", "ISO_TIME"],
            keep="last",
        )
        .reset_index(drop=True)
    )

    return df


def build_examples(df):
    # Construct a lookup for the position six hours ahead.
    future = df[
        ["SID", "ISO_TIME", "LAT", "LON"]
    ].copy()

    future = future.rename(
        columns={
            "ISO_TIME": "TARGET_TIME",
            "LAT": "TARGET_LAT",
            "LON": "TARGET_LON",
        }
    )

    # Match observations from the same storm at exactly t + 6 hours.
    current = df.copy()

    current["TARGET_TIME"] = (
        current["ISO_TIME"]
        + pd.Timedelta(hours=FORECAST_HOURS)
    )

    examples = current.merge(
        future,
        on=["SID", "TARGET_TIME"],
        how="inner",
        validate="one_to_one",
    )

    # Find the immediately previous observation within each storm.
    previous = df[
        ["SID", "ISO_TIME", "LAT", "LON"]
    ].copy()

    previous = previous.rename(
        columns={
            "ISO_TIME": "PREVIOUS_TIME",
            "LAT": "PREV_LAT",
            "LON": "PREV_LON",
        }
    )

    examples = examples.merge(
        previous,
        left_on=[
            "SID",
            examples["ISO_TIME"]
            - pd.Timedelta(hours=HISTORY_HOURS),
        ],
        right_on=["SID", "PREVIOUS_TIME"],
        how="left",
        validate="many_to_one",
    )

    # Require an actual observation three hours before the current one.
    examples = examples.dropna(
        subset=["PREV_LAT", "PREV_LON"]
    ).copy()

    # Predict displacement from the current position.
    examples["DELTA_LAT"] = (
        examples["TARGET_LAT"] - examples["LAT"]
    )

    # Wrap longitude displacement so crossing the date line
    # does not create an artificial displacement near 360 degrees.
    examples["DELTA_LON"] = (
        (examples["TARGET_LON"] - examples["LON"] + 180)
        % 360
    ) - 180

    examples["PREV_DELTA_LAT"] = (
        examples["LAT"] - examples["PREV_LAT"]
    )

    examples["PREV_DELTA_LON"] = (
        (examples["LON"] - examples["PREV_LON"] + 180)
        % 360
    ) - 180

    examples["MONTH"] = examples["ISO_TIME"].dt.month
    examples["HOUR"] = examples["ISO_TIME"].dt.hour

    # Cyclical encoding preserves the relationship between
    # December and January, and between 23:00 and 00:00.
    examples["MONTH_SIN"] = np.sin(
        2 * np.pi * examples["MONTH"] / 12
    )
    examples["MONTH_COS"] = np.cos(
        2 * np.pi * examples["MONTH"] / 12
    )
    examples["HOUR_SIN"] = np.sin(
        2 * np.pi * examples["HOUR"] / 24
    )
    examples["HOUR_COS"] = np.cos(
        2 * np.pi * examples["HOUR"] / 24
    )

    # The model can work without wind data.
    examples["WIND_KT"] = examples["WIND_KT"].fillna(-1)

    feature_columns = [
    "LAT",
    "LON",
    "PREV_DELTA_LAT",
    "PREV_DELTA_LON",
    "WIND_KT",
    "MONTH_SIN",
    "MONTH_COS",
    "HOUR_SIN",
    "HOUR_COS",
]

    # Missing motion metadata is represented explicitly.
    examples["STORM_SPEED"] = (
        examples["STORM_SPEED"].fillna(-1)
    )
    examples["STORM_DIR"] = (
        examples["STORM_DIR"].fillna(-1)
    )

    output_columns = [
        "SID",
    "SEASON",
    "ISO_TIME",
    "TARGET_TIME",
    "LAT",
    "LON",
    "PREV_LAT",
    "PREV_LON",
    "TARGET_LAT",
    "TARGET_LON",
    "DELTA_LAT",
    "DELTA_LON",
    *feature_columns,
    ]
    output_columns = list(dict.fromkeys(output_columns))

    result = examples[output_columns].copy()

    result = result.replace(
        [np.inf, -np.inf],
        np.nan,
    )

    result = result.dropna(
        subset=feature_columns + [
            "DELTA_LAT",
            "DELTA_LON",
        ]
    )

    return result, feature_columns


def main():
    print("Loading historical cyclone data...")
    df = load_data()

    print(f"Valid observations: {len(df):,}")
    print(f"Unique storms: {df['SID'].nunique():,}")

    print("\nConstructing six-hour-ahead examples...")
    result, features = build_examples(df)

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    result.to_csv(OUTPUT_PATH, index=False)

    print("\nDataset preparation complete.")
    print(f"Training examples: {len(result):,}")
    print(f"Unique storms: {result['SID'].nunique():,}")
    print(f"Output file: {OUTPUT_PATH}")

    print("\nFeature columns:")
    for feature in features:
        print(f"  - {feature}")

    print("\nTarget columns:")
    print("  - DELTA_LAT")
    print("  - DELTA_LON")

    print("\nSample rows:")
    print(result.head(5).to_string(index=False))

    print("\nExamples by season:")
    print(
        result.groupby("SEASON").size()
        .tail(10)
        .to_string()
    )


if __name__ == "__main__":
    main()