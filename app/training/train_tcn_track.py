import mlflow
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
    a = (
        np.sin(dlat / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    )
    return 2 * radius_km * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


class Chomp1d(nn.Module):
    """Remove right-side padding so convolutions remain causal."""

    def __init__(self, amount):
        super().__init__()
        self.amount = amount

    def forward(self, x):
        return x[:, :, :-self.amount].contiguous() if self.amount else x


class TemporalBlock(nn.Module):
    def __init__(self, in_channels, out_channels, kernel_size, dilation, dropout):
        super().__init__()
        padding = (kernel_size - 1) * dilation
        self.net = nn.Sequential(
            nn.Conv1d(
                in_channels, out_channels, kernel_size,
                padding=padding, dilation=dilation
            ),
            Chomp1d(padding),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Conv1d(
                out_channels, out_channels, kernel_size,
                padding=padding, dilation=dilation
            ),
            Chomp1d(padding),
            nn.ReLU(),
            nn.Dropout(dropout),
        )
        self.downsample = (
            nn.Conv1d(in_channels, out_channels, kernel_size=1)
            if in_channels != out_channels else nn.Identity()
        )
        self.activation = nn.ReLU()

    def forward(self, x):
        return self.activation(self.net(x) + self.downsample(x))


class TrackTCN(nn.Module):
    """Input: [batch, time, features]; output: scaled 6-hour displacement."""

    def __init__(self, input_size, channels=(64, 64, 64), kernel_size=3, dropout=0.15):
        super().__init__()
        blocks = []
        in_channels = input_size
        for level, out_channels in enumerate(channels):
            blocks.append(
                TemporalBlock(
                    in_channels=in_channels,
                    out_channels=out_channels,
                    kernel_size=kernel_size,
                    dilation=2 ** level,
                    dropout=dropout,
                )
            )
            in_channels = out_channels
        self.tcn = nn.Sequential(*blocks)
        self.head = nn.Sequential(
            nn.LayerNorm(channels[-1]),
            nn.Linear(channels[-1], 32),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(32, 2),
        )

    def forward(self, x):
        # Conv1d expects [batch, features, time].
        z = self.tcn(x.transpose(1, 2))
        return self.head(z[:, :, -1])


def summarize_errors(errors):
    return {
        "samples": int(len(errors)),
        "mean_km": float(np.mean(errors)) if len(errors) else None,
        "median_km": float(np.median(errors)) if len(errors) else None,
        "p90_km": float(np.percentile(errors, 90)) if len(errors) else None,
    }


def wrap_lon(lon):
    return ((lon + 180.0) % 360.0) - 180.0


def main():
    parser = argparse.ArgumentParser(
        description="Train and evaluate a direct six-hour StormPath TCN."
    )
    parser.add_argument("--data-dir", default="data/processed/lstm")
    parser.add_argument(
        "--source-csv", default="data/processed/track_6h_calendar_year_v2.csv"
    )
    parser.add_argument("--output-dir", default="app/models/artifacts")
    parser.add_argument("--epochs", type=int, default=60)
    parser.add_argument("--batch-size", type=int, default=1024)
    parser.add_argument("--channels", type=int, nargs="+", default=[64, 64, 64])
    parser.add_argument("--kernel-size", type=int, default=3)
    parser.add_argument("--dropout", type=float, default=0.15)
    parser.add_argument("--learning-rate", type=float, default=1e-3)
    parser.add_argument("--patience", type=int, default=10)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--validation-only",
        action="store_true",
        help="Train and select the best checkpoint using validation data only; skip test evaluation.",
    )
    args = parser.parse_args()

    # MLflow tracking uses a SQLite database at the project root.
    project_root = Path(__file__).resolve().parents[2]
    mlflow_db = project_root / "mlflow.db"
    mlflow.set_tracking_uri(f"sqlite:///{mlflow_db.as_posix()}")
    mlflow.set_experiment("StormPath-TCN")
    mlflow.start_run(run_name=Path(args.output_dir).name)

    mlflow.log_params({
        "epochs": args.epochs,
        "batch_size": args.batch_size,
        "channels": str(args.channels),
        "kernel_size": args.kernel_size,
        "dropout": args.dropout,
        "learning_rate": args.learning_rate,
        "patience": args.patience,
        "seed": args.seed,
        "validation_only": args.validation_only,
        "model_type": "TCN",
    })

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
        raise SystemExit(
            "Prepared NPZ/metadata not found. Run prepare_lstm_data.py first."
        )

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
    source = source.dropna(subset=["TIME"]).sort_values(["SID", "TIME"])
    source = source.drop_duplicates(["SID", "TIME"], keep="first")
    source_key = source.set_index(["SID", "TIME"], drop=False)

    current_lats, current_lons, previous_lats, previous_lons = [], [], [], []
    missing_keys = 0
    for row in metadata.itertuples(index=False):
        sid = str(row.SID)
        t = pd.Timestamp(row.input_end_time)
        t = t.tz_convert("UTC") if t.tzinfo else t.tz_localize("UTC")
        try:
            cur = source_key.loc[(sid, t)]
        except KeyError:
            current_lats.append(np.nan)
            current_lons.append(np.nan)
            previous_lats.append(np.nan)
            previous_lons.append(np.nan)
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
            f"Could not match {missing_keys} sequence metadata rows to source observations."
        )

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

    y_train_meta = metadata[metadata["split"] == "train"].reset_index(drop=True)
    y_val_meta = metadata[metadata["split"] == "validation"].reset_index(drop=True)
    y_test_meta = metadata[metadata["split"] == "test"].reset_index(drop=True)

    def current_pos(frame):
        return frame[["current_lat", "current_lon"]].to_numpy(dtype=np.float64)

    train_current = current_pos(y_train_meta)
    val_current = current_pos(y_val_meta)
    test_current = current_pos(y_test_meta)

    def displacement(target, current):
        dlat = target[:, 0] - current[:, 0]
        dlon = (target[:, 1] - current[:, 1] + 180.0) % 360.0 - 180.0
        return np.column_stack([dlat, dlon]).astype(np.float32)

    y_train_delta = displacement(y_train_abs, train_current)
    y_val_delta = displacement(y_val_abs, val_current)

    # Fit target scaling on training data only.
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
    print(f"TCN channels: {args.channels}; kernel size: {args.kernel_size}")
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

    model = TrackTCN(
        input_size=X_train.shape[2],
        channels=tuple(args.channels),
        kernel_size=args.kernel_size,
        dropout=args.dropout,
    ).to(device)
    optimizer = torch.optim.AdamW(
        model.parameters(), lr=args.learning_rate, weight_decay=1e-4
    )
    criterion = nn.SmoothL1Loss()

    best_val = float("inf")
    best_epoch = 0
    stale_epochs = 0
    model_path = output_dir / "track_6h_tcn.pt"
    metrics_path = output_dir / "track_6h_tcn_metrics.json"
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
            with torch.autocast(
                device_type=device.type, dtype=torch.float16, enabled=use_amp
            ):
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
                with torch.autocast(
                    device_type=device.type, dtype=torch.float16, enabled=use_amp
                ):
                    pred = model(xb)
                    loss = criterion(pred, yb)
                val_loss_total += float(loss.item()) * len(xb)
                val_count += len(xb)
                val_preds_scaled.append(pred.float().cpu().numpy())

        val_pred_delta = np.concatenate(val_preds_scaled) * target_std + target_mean
        val_pred_pos = np.column_stack([
            val_current[:, 0] + val_pred_delta[:, 0],
            wrap_lon(val_current[:, 1] + val_pred_delta[:, 1]),
        ])
        val_errors = haversine_km(
            val_pred_pos[:, 0], val_pred_pos[:, 1],
            y_val_abs[:, 0], y_val_abs[:, 1]
        )
        val_mean_km = float(np.mean(val_errors))
        mlflow.log_metric(
            "validation_mean_error_km",
            val_mean_km,
            step=epoch,
        )
        
        train_loss = train_loss_total / max(train_count, 1)
        val_loss = val_loss_total / max(val_count, 1)
        history.append({
            "epoch": epoch,
            "train_loss": train_loss,
            "validation_loss": val_loss,
            "validation_mean_error_km": val_mean_km,
        })
        print(
            f"Epoch {epoch:03d}/{args.epochs} | "
            f"train_loss={train_loss:.5f} | val_loss={val_loss:.5f} | "
            f"val_mean_error={val_mean_km:.2f} km"
        )

        if val_mean_km < best_val:
            best_val = val_mean_km
            best_epoch = epoch
            stale_epochs = 0
            torch.save({
                "model_state_dict": model.state_dict(),
                "input_size": X_train.shape[2],
                "channels": list(args.channels),
                "kernel_size": args.kernel_size,
                "dropout": args.dropout,
                "target_mean": target_mean.tolist(),
                "target_std": target_std.tolist(),
                "feature_count": int(X_train.shape[2]),
                "sequence_length": int(X_train.shape[1]),
                "seed": args.seed,
                "best_epoch": best_epoch,
                "best_validation_mean_error_km": best_val,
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
    if args.validation_only:
        history_csv = Path("results/validation/track_6h_tcn_training_history.csv")
        history_csv.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(history).to_csv(history_csv, index=False)

        results = {
            "model": "direct six-hour TCN",
            "evaluation_mode": "validation_only",
            "best_epoch": int(best_epoch),
            "best_validation_mean_error_km": float(best_val),
            "device": str(device),
            "gpu_name": (
                torch.cuda.get_device_name(0)
                if device.type == "cuda"
                else None
            ),
            "sequence_shape": list(X_train.shape[1:]),
            "feature_count": int(X_train.shape[2]),
            "sample_counts": {
                "train": len(X_train),
                "validation": len(X_val),
            },
            "history": history,
            "artifacts": {
                "model": str(model_path),
                "metrics": str(metrics_path),
                "history": str(history_csv),
            },
            "notes": [
                "Best checkpoint selected using validation mean haversine error.",
                "Test predictions and test metrics were not evaluated in this run.",
                "Target scaling was fitted using training data only.",
            ],
        }

        metrics_path.write_text(
            json.dumps(results, indent=2),
            encoding="utf-8",
        )
        # Record the selected checkpoint and validation results.
        mlflow.log_metric(
            "best_validation_mean_error_km",
            float(best_val),
        )

        mlflow.log_metric(
            "best_epoch",
            int(best_epoch),
        )

        mlflow.log_artifact(str(model_path), artifact_path="model")
        mlflow.log_artifact(str(metrics_path), artifact_path="metrics")
        mlflow.log_artifact(str(history_csv), artifact_path="training_history")

        mlflow.end_run()

        print("\n=== Validation-only training complete ===")
        print(f"Best validation mean error: {best_val:.4f} km")
        print(f"Best epoch: {best_epoch}")
        print(f"Checkpoint: {model_path}")
        print(f"Metrics: {metrics_path}")
        print(f"History: {history_csv}")
        print("Test evaluation skipped.")
        return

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
                with torch.autocast(
                    device_type=device.type, dtype=torch.float16, enabled=use_amp
                ):
                    pred = model(xb)
                result.append(pred.float().cpu().numpy())
        return np.concatenate(result) * target_std + target_mean

    test_pred_delta = predict_delta(X_test)
    test_pred_pos = np.column_stack([
        test_current[:, 0] + test_pred_delta[:, 0],
        wrap_lon(test_current[:, 1] + test_pred_delta[:, 1]),
    ])
    tcn_errors = haversine_km(
        test_pred_pos[:, 0], test_pred_pos[:, 1],
        y_test_abs[:, 0], y_test_abs[:, 1]
    )

    # Match LSTM's persistence baseline: extrapolate the latest 3-hour movement.
    prev_current = y_test_meta[
        ["previous_lat_3h", "previous_lon_3h"]
    ].to_numpy(dtype=np.float64)
    valid_baseline = np.isfinite(prev_current).all(axis=1)
    baseline_pred = np.column_stack([
        test_current[valid_baseline, 0]
        + 2.0 * (
            test_current[valid_baseline, 0] - prev_current[valid_baseline, 0]
        ),
        wrap_lon(
            test_current[valid_baseline, 1]
            + 2.0 * (
                (
                    test_current[valid_baseline, 1]
                    - prev_current[valid_baseline, 1] + 180.0
                ) % 360.0 - 180.0
            )
        ),
    ])
    baseline_errors = haversine_km(
        baseline_pred[:, 0], baseline_pred[:, 1],
        y_test_abs[valid_baseline, 0], y_test_abs[valid_baseline, 1]
    )

    results_dir = Path("results/validation")
    results_dir.mkdir(parents=True, exist_ok=True)
    pred_csv = results_dir / "track_6h_tcn_test_predictions.csv"
    history_csv = results_dir / "track_6h_tcn_training_history.csv"

    pred_frame = y_test_meta[
        ["SID", "input_end_time", "target_time"]
    ].copy().reset_index(drop=True)
    pred_frame["actual_lat"] = y_test_abs[:, 0]
    pred_frame["actual_lon"] = y_test_abs[:, 1]
    pred_frame["tcn_pred_lat"] = test_pred_pos[:, 0]
    pred_frame["tcn_pred_lon"] = test_pred_pos[:, 1]
    pred_frame["tcn_error_km"] = tcn_errors
    pred_frame["persistence_error_km"] = np.nan
    pred_frame.loc[valid_baseline, "persistence_error_km"] = baseline_errors
    pred_frame.to_csv(pred_csv, index=False)
    pd.DataFrame(history).to_csv(history_csv, index=False)

    results = {
        "model": "direct six-hour TCN",
        "best_epoch": int(best_epoch),
        "best_validation_mean_error_km": float(best_val),
        "device": str(device),
        "gpu_name": torch.cuda.get_device_name(0) if device.type == "cuda" else None,
        "sequence_shape": list(X_train.shape[1:]),
        "feature_count": int(X_train.shape[2]),
        "sample_counts": {
            "train": len(X_train), "validation": len(X_val), "test": len(X_test)
        },
        "test_tcn_error": summarize_errors(tcn_errors),
        "test_persistence_error_same_samples": summarize_errors(baseline_errors),
        "persistence_samples_with_valid_previous_position": int(valid_baseline.sum()),
        "test_tcn_improvement_vs_persistence_pct": (
            float((1 - np.mean(tcn_errors) / np.mean(baseline_errors)) * 100)
            if len(tcn_errors) and len(baseline_errors) else None
        ),
        "history": history,
        "artifacts": {
            "model": str(model_path),
            "metrics": str(metrics_path),
            "predictions": str(pred_csv),
            "history": str(history_csv),
        },
        "notes": [
            "Best checkpoint selected using validation mean haversine error.",
            "The held-out test set was not used for checkpoint selection.",
            "Uses the same prepared sequences and split as the LSTM experiment.",
            "Persistence baseline extrapolates the latest three-hour movement over six hours.",
        ],
    }
    metrics_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    # Record final evaluation results separately from checkpoint selection.
    mlflow.log_metric(
        "best_validation_mean_error_km",
        float(best_val),
    )

    mlflow.log_metric(
        "best_epoch",
        int(best_epoch),
    )

    mlflow.log_metric(
        "test_mean_error_km",
        float(results["test_tcn_error"]["mean_km"]),
    )

    mlflow.log_metric(
        "test_median_error_km",
        float(results["test_tcn_error"]["median_km"]),
    )

    mlflow.log_metric(
        "test_p90_error_km",
        float(results["test_tcn_error"]["p90_km"]),
    )

    mlflow.log_artifact(str(model_path), artifact_path="model")
    mlflow.log_artifact(str(metrics_path), artifact_path="metrics")
    mlflow.log_artifact(str(pred_csv), artifact_path="test_predictions")
    mlflow.log_artifact(str(history_csv), artifact_path="training_history")

    mlflow.end_run()

    print("\n=== Final held-out test results ===")
    print("TCN:", json.dumps(results["test_tcn_error"], indent=2))
    print(
        "Persistence on same valid subset:",
        json.dumps(results["test_persistence_error_same_samples"], indent=2)
    )
    print(
        "TCN improvement vs persistence: "
        f"{results['test_tcn_improvement_vs_persistence_pct']:.2f}%"
    )
    print("\nSaved:")
    print(f"  {model_path}")
    print(f"  {metrics_path}")
    print(f"  {pred_csv}")
    print(f"  {history_csv}")


if __name__ == "__main__":
    main()
