import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

FEATURES = [
    "LAT", "LON", "WIND_KT", "WIND_MISSING",
    "PREV_DELTA_LAT", "PREV_DELTA_LON",
    "MONTH_SIN", "MONTH_COS", "HOUR_SIN", "HOUR_COS",
]
TARGETS = ["TARGET_LAT", "TARGET_LON"]


def main():
    parser = argparse.ArgumentParser(
        description="Prepare storm-separated, regular-cadence sequences for the StormPath LSTM."
    )
    parser.add_argument("--input", default="data/processed/track_6h_calendar_year_v2.csv")
    parser.add_argument("--output-dir", default="data/processed/lstm")
    parser.add_argument("--sequence-length", type=int, default=8)
    parser.add_argument("--cadence-hours", type=int, default=3)
    parser.add_argument("--horizon-hours", type=int, default=6)
    parser.add_argument("--test-end-year", type=int, default=2025)
    args = parser.parse_args()

    source = Path(args.input)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    if not source.exists():
        raise SystemExit(f"CSV not found: {source}")
    if args.sequence_length < 2:
        raise SystemExit("--sequence-length must be at least 2")

    df = pd.read_csv(source, low_memory=False)
    required = set([
        "SID", "ISO_TIME", "TARGET_TIME", "LAT", "LON", "TARGET_LAT",
        "TARGET_LON", "PREV_DELTA_LAT", "PREV_DELTA_LON", "WIND_KT",
        "MONTH_SIN", "MONTH_COS", "HOUR_SIN", "HOUR_COS",
    ])
    missing = sorted(required - set(df.columns))
    if missing:
        raise SystemExit(f"Missing required columns: {missing}")

    df["TIME"] = pd.to_datetime(df["ISO_TIME"], errors="coerce", utc=True)
    df["TARGET_TIME_PARSED"] = pd.to_datetime(
        df["TARGET_TIME"], errors="coerce", utc=True
    )
    if df["TIME"].isna().any() or df["TARGET_TIME_PARSED"].isna().any():
        raise SystemExit("Invalid timestamps found. Fix these before sequence generation.")

    numeric = [
        "LAT", "LON", "TARGET_LAT", "TARGET_LON", "PREV_DELTA_LAT",
        "PREV_DELTA_LON", "WIND_KT", "MONTH_SIN", "MONTH_COS",
        "HOUR_SIN", "HOUR_COS",
    ]
    for col in numeric:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    required_numeric = [c for c in numeric if c != "WIND_KT"]
    if df[required_numeric].isna().any().any():
        bad = df[required_numeric].isna().sum()
        raise SystemExit("Invalid required numeric values:\n" + bad[bad > 0].to_string())

    delta = (
        (df["TARGET_TIME_PARSED"] - df["TIME"]).dt.total_seconds() / 3600
    )
    if not delta.eq(args.horizon_hours).all():
        raise SystemExit(
            f"Not every row has a {args.horizon_hours}-hour target. "
            "Review TARGET_TIME before continuing."
        )

    # Treat -1 as unavailable wind speed, not as a physical measurement.
    df["WIND_MISSING"] = (df["WIND_KT"].isna() | df["WIND_KT"].eq(-1)).astype(float)
    df.loc[df["WIND_KT"].eq(-1), "WIND_KT"] = np.nan

    # Split entire storms by their earliest observed timestamp.
    first_year = df.groupby("SID")["TIME"].min().dt.year

    def get_split(year):
        if year < 2020:
            return "train"
        if 2020 <= year <= 2022:
            return "validation"
        if 2023 <= year <= args.test_end_year:
            return "test"
        return "excluded"

    sid_split = {sid: get_split(int(year)) for sid, year in first_year.items()}
    df["SPLIT"] = df["SID"].map(sid_split)

    # Keep target times no later than the end of the requested evaluation period.
    end_exclusive = pd.Timestamp(f"{args.test_end_year + 1}-01-01T00:00:00Z")
    df = df[df["TARGET_TIME_PARSED"] < end_exclusive].copy()
    df = df.sort_values(["SID", "TIME"]).reset_index(drop=True)

    # Fit wind imputation and feature scaling using training storms only.
    train_rows = df[df["SPLIT"] == "train"]
    valid_wind = train_rows["WIND_KT"].dropna()
    if valid_wind.empty:
        raise SystemExit("No valid training wind speeds available for imputation.")
    wind_median = float(valid_wind.median())
    df["WIND_KT"] = df["WIND_KT"].fillna(wind_median)

    train_features = df.loc[df["SPLIT"] == "train", FEATURES].to_numpy(dtype=np.float64)
    if len(train_features) == 0:
        raise SystemExit("No training rows remain.")
    means = train_features.mean(axis=0)
    stds = train_features.std(axis=0)
    stds[stds < 1e-8] = 1.0

    X = {s: [] for s in ("train", "validation", "test")}
    y = {s: [] for s in ("train", "validation", "test")}
    metadata = {s: [] for s in ("train", "validation", "test")}
    cadence = pd.Timedelta(hours=args.cadence_hours)
    seq_len = args.sequence_length

    for sid, g in df.groupby("SID", sort=False):
        split = str(g["SPLIT"].iloc[0])
        if split not in X:
            continue
        g = g.sort_values("TIME").reset_index(drop=True)
        times = g["TIME"]
        feats = g[FEATURES].to_numpy(dtype=np.float64)

        for end in range(seq_len - 1, len(g)):
            start = end - seq_len + 1
            window_times = times.iloc[start:end + 1]
            if len(window_times) != seq_len:
                continue
            if not window_times.diff().dropna().eq(cadence).all():
                continue

            target_time = g.loc[end, "TARGET_TIME_PARSED"]
            if target_time >= end_exclusive:
                continue
            target = g.loc[end, TARGETS].to_numpy(dtype=np.float64)
            if not np.isfinite(target).all():
                continue

            x = (feats[start:end + 1] - means) / stds
            X[split].append(x.astype(np.float32))
            y[split].append(target.astype(np.float32))
            metadata[split].append({
                "SID": str(sid),
                "input_start_time": window_times.iloc[0].isoformat(),
                "input_end_time": window_times.iloc[-1].isoformat(),
                "target_time": target_time.isoformat(),
                "target_lat": float(target[0]),
                "target_lon": float(target[1]),
                "split": split,
            })

    n_features = len(FEATURES)
    for split in X:
        X[split] = np.asarray(X[split], dtype=np.float32).reshape(-1, seq_len, n_features)
        y[split] = np.asarray(y[split], dtype=np.float32).reshape(-1, 2)

    npz_path = out / "lstm_track_6h_sequences.npz"
    np.savez_compressed(
        npz_path,
        X_train=X["train"], y_train=y["train"],
        X_validation=X["validation"], y_validation=y["validation"],
        X_test=X["test"], y_test=y["test"],
    )

    all_meta = [row for split in metadata for row in metadata[split]]
    meta_path = out / "lstm_track_6h_sequence_metadata.csv"
    pd.DataFrame(all_meta).to_csv(meta_path, index=False)

    summary = {
        "source_csv": str(source),
        "sequence_length": seq_len,
        "cadence_hours": args.cadence_hours,
        "horizon_hours": args.horizon_hours,
        "feature_columns": FEATURES,
        "target_columns": TARGETS,
        "wind_sentinel": -1,
        "wind_imputation_median_from_training_storms": wind_median,
        "scaling": "mean/std fitted on rows from training storms only",
        "split_definition": {
            "train": "storm first-observation year < 2020",
            "validation": "storm first-observation year 2020-2022",
            "test": f"storm first-observation year 2023-{args.test_end_year}",
            "excluded": "storms outside the defined year ranges",
        },
        "storms_by_split": {
            s: int(sum(v == s for v in sid_split.values()))
            for s in ("train", "validation", "test", "excluded")
        },
        "samples_by_split": {s: int(len(X[s])) for s in X},
        "shapes": {s: {"X": list(X[s].shape), "y": list(y[s].shape)} for s in X},
        "source_rows_with_wind_sentinel_-1": int(
            (pd.read_csv(source, usecols=["WIND_KT"])["WIND_KT"] == -1).sum()
        ),
        "artifacts": [str(npz_path), str(meta_path)],
    }
    summary_path = out / "lstm_track_6h_data_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\n=== LSTM sequence preparation ===")
    print(f"Source rows: {len(pd.read_csv(source, usecols=['SID'])):,}")
    print(f"Rows retained through target year {args.test_end_year}: {len(df):,}")
    print("Storms by split:", summary["storms_by_split"])
    print(f"Wind imputation median (training storms): {wind_median:.2f} kt")
    print("\nSamples and tensor shapes:")
    for s in ("train", "validation", "test"):
        print(f"{s:10s} X={X[s].shape}, y={y[s].shape}")
    print("\nCreated:")
    print(f"  {npz_path}")
    print(f"  {meta_path}")
    print(f"  {summary_path}")
    print("The source CSV and XGBoost artifacts were not modified.")

    if any(len(X[s]) == 0 for s in ("train", "validation", "test")):
        print("\nWARNING: A split has zero sequences. Inspect the summary before training.")


if __name__ == "__main__":
    main()
