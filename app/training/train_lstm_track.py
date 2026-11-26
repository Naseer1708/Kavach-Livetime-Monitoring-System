import argparse
import json
import random
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset


def haversine_km(lat1, lon1, lat2, lon2):
    radius_km = 6371.0088
    lat1, lon1, lat2, lon2 = [
        np.radians(np.asarray(v, dtype=np.float64))
        for v in (lat1, lon1, lat2, lon2)
    ]
    dlat = lat2 - lat1
    dlon = (lon2 - lon1 + np.pi) % (2 * np.pi) - np.pi
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    return 2 * radius_km * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


class TrackLSTM(nn.Module):
    def __init__(self, input_size, hidden_size=64, num_layers=1, dropout=0.15):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )
        self.head = nn.Sequential(
            nn.LayerNorm(hidden_size),
            nn.Linear(hidden_size, 32),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(32, 2),
        )

    def forward(self, x):
        sequence_output, _ = self.lstm(x)
        return self.head(sequence_output[:, -1, :])


def summarize_errors(errors):
    return {
        "samples": int(len(errors)),
        "mean_km": float(np.mean(errors)) if len(errors) else None,
        "median_km": float(np.median(errors)) if len(errors) else None,
        "p90_km": float(np.percentile(errors, 90)) if len(errors) else None,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Train and evaluate a direct six-hour StormPath LSTM baseline."
    )
    parser.add_argument("--data-dir", default="data/processed/lstm")
    parser.add_argument("--source-csv", default="data/processed/track_6h_calendar_year_v2.csv")
    parser.add_argument("--output-dir", default="app/models/artifacts")
    parser.add_argument("--epochs", type=int, default=60)
    parser.add_argument("--batch-size", type=int, default=1024)
    parser.add_argument("--hidden-size", type=int, default=64)
    parser.add_argument("--layers", type=int, default=1)
    parser.add_argument("--dropout", type=float, default=0.15)
    parser.add_argument("--learning-rate", type=float, default=1e-3)
    parser.add_argument("--patience", type=int, default=10)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)

    data_dir = Path(args.data_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    npz_path = data_dir / "lstm_track_6h_sequences.npz"
    meta_path = data_dir / "lstm_track_6h_sequence_metadata.csv"
    if not npz_path.exists() or not meta_path.exists():
        raise SystemExit("Prepared NPZ/metadata not found. Run prepare_lstm_data.py first.")

    with np.load(npz_path) as z:
        X_train = z["X_train"].astype(np.float32)
        y_train_abs = z["y_train"].astype(np.float32)
        X_val = z["X_validation"].astype(np.float32)
        y_val_abs = z["y_validation"].astype(np.float32)
        X_test = z["X_test"].astype(np.float32)
        y_test_abs = z["y_test"].astype(np.float32)

    metadata = pd.read_csv(meta_path, dtype={"SID": str})
    source = pd.read_csv(args.source_csv, low_memory=False, dtype={"SID": str})
    source["TIME"] = pd.to_datetime(source["ISO_TIME"], errors="coerce", utc=True)
    source["TARGET_TIME_PARSED"] = pd.to_datetime(
        source["TARGET_TIME"], errors="coerce", utc=True
    )
    source = source.dropna(subset=["TIME"]).sort_values(["SID", "TIME"])
    # Keep one row per storm-time (the preparation audit already checked duplicates).
    source = source.drop_duplicates(["SID", "TIME"], keep="first")
    source_key = source.set_index(["SID", "TIME"], drop=False)

    # Metadata maps each sequence to its final input observation. Build its current
    # position and the preceding 3-hour position from the original, unscaled data.
    current_lats, current_lons, previous_lats, previous_lons = [], [], [], []
    missing_keys = 0
    for row in metadata.itertuples(index=False):
        sid = str(row.SID)
        t = pd.Timestamp(row.input_end_time)
        t = t.tz_convert("UTC") if t.tzinfo else t.tz_localize("UTC")
        try:
            cur = source_key.loc[(sid, t)]
        except KeyError:
            current_lats.append(np.nan); current_lons.append(np.nan)
            previous_lats.append(np.nan); previous_lons.append(np.nan)
            missing_keys += 1
            continue
        if isinstance(cur, pd.DataFrame):
            cur = cur.iloc[0]
        current_lats.append(float(cur["LAT"]))
        current_lons.append(float(cur["LON"]))
        prev_time = t - pd.Timedelta(hours=3)
        try:
            prev = source_key.loc[(sid, prev_time)]
            if isinstance(prev, pd.DataFrame):
                prev = prev.iloc[0]
            previous_lats.append(float(prev["LAT"]))
            previous_lons.append(float(prev["LON"]))
        except KeyError:
            previous_lats.append(np.nan)
            previous_lons.append(np.nan)

    metadata["current_lat"] = current_lats
    metadata["current_lon"] = current_lons
    metadata["previous_lat_3h"] = previous_lats
    metadata["previous_lon_3h"] = previous_lons

    if missing_keys:
        raise SystemExit(
            f"Could not match {missing_keys} sequence metadata rows to source observations. "
            "Do not continue until timestamp matching is fixed."
        )

    # Verify tensor and metadata ordering and lengths before relying on paired rows.
    expected_lengths = {
        "train": len(X_train),
        "validation": len(X_val),
        "test": len(X_test),
    }
    actual_lengths = metadata["split"].value_counts().to_dict()
    for split, expected in expected_lengths.items():
        actual = int(actual_lengths.get(split, 0))
        if actual != expected:
            raise SystemExit(
                f"Metadata/tensor count mismatch for {split}: {actual} vs {expected}"
            )

    # Direct target is six-hour displacement from the final input point. Longitude
    # displacement is wrapped to the shortest signed angular difference.
    def displacement(target, current):
        dlat = target[:, 0] - current[:, 0]
        dlon = (target[:, 1] - current[:, 1] + 180.0) % 360.0 - 180.0
        return np.column_stack([dlat, dlon]).astype(np.float32)

    y_train_meta = metadata[metadata["split"] == "train"]
    y_val_meta = metadata[metadata["split"] == "validation"]
    y_test_meta = metadata[metadata["split"] == "test"]

    def current_pos(frame):
        return frame[["current_lat", "current_lon"]].to_numpy(dtype=np.float64)

    train_current = current_pos(y_train_meta)
    val_current = current_pos(y_val_meta)
    test_current = current_pos(y_test_meta)

    y_train_delta = displacement(y_train_abs, train_current)
    y_val_delta = displacement(y_val_abs, val_current)
    y_test_delta = displacement(y_test_abs, test_current)

    # Scale targets using training targets only.
    target_mean = y_train_delta.mean(axis=0)
    target_std = y_train_delta.std(axis=0)
    target_std[target_std < 1e-8] = 1.0
    y_train_scaled = (y_train_delta - target_mean) / target_std
    y_val_scaled = (y_val_delta - target_mean) / target_std

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")
    if device.type == "cuda":
        print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"Train/validation/test: {len(X_train):,}/{len(X_val):,}/{len(X_test):,}")
    print(f"Input tensor: {X_train.shape[1:]} (timesteps, features)")
    print("Target: six-hour latitude/longitude displacement from final input point")

    train_ds = TensorDataset(
        torch.from_numpy(X_train), torch.from_numpy(y_train_scaled.astype(np.float32))
    )
    val_ds = TensorDataset(
        torch.from_numpy(X_val), torch.from_numpy(y_val_scaled.astype(np.float32))
    )
    train_loader = DataLoader(
        train_ds, batch_size=args.batch_size, shuffle=True,
        pin_memory=(device.type == "cuda"), num_workers=0
    )
    val_loader = DataLoader(
        val_ds, batch_size=args.batch_size, shuffle=False,
        pin_memory=(device.type == "cuda"), num_workers=0
    )

    model = TrackLSTM(
        input_size=X_train.shape[2],
        hidden_size=args.hidden_size,
        num_layers=args.layers,
        dropout=args.dropout,
    ).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate, weight_decay=1e-4)
    criterion = nn.SmoothL1Loss()

    best_val = float("inf")
    best_epoch = 0
    stale_epochs = 0
    model_path = output_dir / "track_6h_lstm.pt"
    history = []
    use_amp = device.type == "cuda"
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp)

    for epoch in range(1, args.epochs + 1):
        model.train()
        train_loss_total = 0.0
        train_count = 0
        for xb, yb in train_loader:
            xb = xb.to(device, non_blocking=True)
            yb = yb.to(device, non_blocking=True)
            optimizer.zero_grad(set_to_none=True)
            with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=use_amp):
                pred = model(xb)
                loss = criterion(pred, yb)
            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            scaler.step(optimizer)
            scaler.update()
            train_loss_total += float(loss.detach().item()) * len(xb)
            train_count += len(xb)

        model.eval()
        val_loss_total = 0.0
        val_count = 0
        val_preds_scaled = []
        with torch.no_grad():
            for xb, yb in val_loader:
                xb = xb.to(device, non_blocking=True)
                yb = yb.to(device, non_blocking=True)
                with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=use_amp):
                    pred = model(xb)
                    loss = criterion(pred, yb)
                val_loss_total += float(loss.item()) * len(xb)
                val_count += len(xb)
                val_preds_scaled.append(pred.float().cpu().numpy())

        val_pred_delta = np.concatenate(val_preds_scaled) * target_std + target_mean
        val_pred_pos = np.column_stack([
            val_current[:, 0] + val_pred_delta[:, 0],
            ((val_current[:, 1] + val_pred_delta[:, 1] + 180.0) % 360.0) - 180.0,
        ])
        val_errors = haversine_km(
            val_pred_pos[:, 0], val_pred_pos[:, 1],
            y_val_abs[:, 0], y_val_abs[:, 1]
        )
        val_mean_km = float(np.mean(val_errors))
        train_loss = train_loss_total / max(train_count, 1)
        val_loss = val_loss_total / max(val_count, 1)
        history.append({
            "epoch": epoch, "train_loss": train_loss,
            "validation_loss": val_loss, "validation_mean_error_km": val_mean_km,
        })
        print(
            f"Epoch {epoch:03d}/{args.epochs} | "
            f"train_loss={train_loss:.5f} | val_loss={val_loss:.5f} | "
            f"val_mean_error={val_mean_km:.2f} km"
        )

        # Select checkpoint using a physically interpretable validation metric.
        if val_mean_km < best_val:
            best_val = val_mean_km
            best_epoch = epoch
            stale_epochs = 0
            torch.save({
                "model_state_dict": model.state_dict(),
                "input_size": X_train.shape[2],
                "hidden_size": args.hidden_size,
                "num_layers": args.layers,
                "dropout": args.dropout,
                "target_mean": target_mean.tolist(),
                "target_std": target_std.tolist(),
                "feature_count": int(X_train.shape[2]),
                "sequence_length": int(X_train.shape[1]),
                "seed": args.seed,
            }, model_path)
        else:
            stale_epochs += 1
            if stale_epochs >= args.patience:
                print(f"Early stopping after {args.patience} epochs without validation improvement.")
                break

    checkpoint = torch.load(model_path, map_location=device, weights_only=False)
    model.load_state_dict(checkpoint["model_state_dict"])
    target_mean = np.asarray(checkpoint["target_mean"], dtype=np.float64)
    target_std = np.asarray(checkpoint["target_std"], dtype=np.float64)

    def predict_delta(Xarr):
        model.eval()
        result = []
        loader = DataLoader(
            TensorDataset(torch.from_numpy(Xarr)),
            batch_size=args.batch_size, shuffle=False, num_workers=0
        )
        with torch.no_grad():
            for (xb,) in loader:
                xb = xb.to(device)
                with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=use_amp):
                    pred = model(xb)
                result.append(pred.float().cpu().numpy())
        scaled = np.concatenate(result)
        return scaled * target_std + target_mean

    test_pred_delta = predict_delta(X_test)
    test_pred_pos = np.column_stack([
        test_current[:, 0] + test_pred_delta[:, 0],
        ((test_current[:, 1] + test_pred_delta[:, 1] + 180.0) % 360.0) - 180.0,
    ])
    lstm_errors = haversine_km(
        test_pred_pos[:, 0], test_pred_pos[:, 1],
        y_test_abs[:, 0], y_test_abs[:, 1]
    )

    # Constant-velocity persistence: last observed 3-hour movement extrapolated to 6h.
    prev_current = y_test_meta[["previous_lat_3h", "previous_lon_3h"]].to_numpy(dtype=np.float64)
    valid_baseline = np.isfinite(prev_current).all(axis=1)
    baseline_pred = np.column_stack([
        test_current[valid_baseline, 0]
        + 2.0 * (test_current[valid_baseline, 0] - prev_current[valid_baseline, 0]),
        (
            test_current[valid_baseline, 1]
            + 2.0 * (
                (test_current[valid_baseline, 1] - prev_current[valid_baseline, 1] + 180.0)
                % 360.0 - 180.0
            ) + 180.0
        ) % 360.0 - 180.0,
    ])
    baseline_errors = haversine_km(
        baseline_pred[:, 0], baseline_pred[:, 1],
        y_test_abs[valid_baseline, 0], y_test_abs[valid_baseline, 1]
    )

    results = {
        "model": "direct six-hour LSTM",
        "best_epoch": int(best_epoch),
        "best_validation_mean_error_km": float(best_val),
        "device": str(device),
        "gpu_name": torch.cuda.get_device_name(0) if device.type == "cuda" else None,
        "sequence_shape": list(X_train.shape[1:]),
        "feature_count": int(X_train.shape[2]),
        "sample_counts": {"train": len(X_train), "validation": len(X_val), "test": len(X_test)},
        "test_lstm_error": summarize_errors(lstm_errors),
        "test_persistence_error_same_samples": summarize_errors(baseline_errors),
        "persistence_samples_with_valid_previous_position": int(valid_baseline.sum()),
        "test_lstm_improvement_vs_persistence_pct": (
            float((1 - np.mean(lstm_errors) / np.mean(baseline_errors)) * 100)
            if len(lstm_errors) and len(baseline_errors) else None
        ),
        "history": history,
        "artifacts": {
            "model": str(model_path),
            "metrics": str(output_dir / "track_6h_lstm_metrics.json"),
            "predictions": str(Path("results/validation/track_6h_lstm_test_predictions.csv")),
        },
        "notes": [
            "The test set was not used for checkpoint selection.",
            "The baseline uses the latest three-hour movement extrapolated over six hours.",
            "XGBoost comparison is a separate next step and must use matching test forecast origins.",
        ],
    }

    results_dir = Path("results/validation")
    results_dir.mkdir(parents=True, exist_ok=True)
    pred_csv = results_dir / "track_6h_lstm_test_predictions.csv"
    pred_frame = y_test_meta[["SID", "input_end_time", "target_time"]].copy().reset_index(drop=True)
    pred_frame["actual_lat"] = y_test_abs[:, 0]
    pred_frame["actual_lon"] = y_test_abs[:, 1]
    pred_frame["lstm_pred_lat"] = test_pred_pos[:, 0]
    pred_frame["lstm_pred_lon"] = test_pred_pos[:, 1]
    pred_frame["lstm_error_km"] = lstm_errors
    pred_frame["persistence_error_km"] = np.nan
    pred_frame.loc[valid_baseline, "persistence_error_km"] = baseline_errors
    pred_frame.to_csv(pred_csv, index=False)

    metrics_path = output_dir / "track_6h_lstm_metrics.json"
    metrics_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    history_path = results_dir / "track_6h_lstm_training_history.csv"
    pd.DataFrame(history).to_csv(history_path, index=False)

    print("\n=== Final held-out test results ===")
    print("LSTM:", json.dumps(results["test_lstm_error"], indent=2))
    print("Persistence on same valid subset:", json.dumps(results["test_persistence_error_same_samples"], indent=2))
    print(f"LSTM improvement vs persistence: {results['test_lstm_improvement_vs_persistence_pct']:.2f}%")
    print("\nSaved:")
    print(f"  {model_path}")
    print(f"  {metrics_path}")
    print(f"  {pred_csv}")
    print(f"  {history_path}")


if __name__ == "__main__":
    main()
