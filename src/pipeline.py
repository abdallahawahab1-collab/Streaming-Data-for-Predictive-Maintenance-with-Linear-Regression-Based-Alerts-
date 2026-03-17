from __future__ import annotations
from pathlib import Path
import pandas as pd
from .alerts import detect_threshold_events
from .config import get_settings
from .data_loader import build_stream_rows, load_robot_csv
from .database import initialize_database, read_table, write_dataframe
from .regression import fit_axis_regressions, score_regressions
from .thresholds import discover_thresholds
from .visualization import save_regression_plots, save_residual_plots

def run_pipeline(project_root: str | Path | None = None) -> dict:
    settings = get_settings(project_root)
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    axes = [f"Axis #{i}" for i in range(1, 9)]

    train_df = load_robot_csv(settings.training_csv)
    test_df = load_robot_csv(settings.synthetic_csv)

    initialize_database(settings.database_url, settings.stream_table, settings.alert_log_table)

    train_stream = build_stream_rows(train_df)
    test_stream = build_stream_rows(test_df)
    write_dataframe(train_stream, settings.database_url, settings.stream_table, if_exists="replace")
    db_train = read_table(settings.database_url, settings.stream_table)
    db_train["timestamp"] = pd.to_datetime(db_train["timestamp"], utc=True, errors="coerce")
    db_train = db_train.sort_values("timestamp").reset_index(drop=True)
    db_train["elapsed_seconds"] = (db_train["timestamp"] - db_train["timestamp"].min()).dt.total_seconds()
    db_train["total_signal"] = db_train[axes].sum(axis=1, skipna=True)

    models, model_summary = fit_axis_regressions(db_train, axes)
    scored_train = score_regressions(db_train, models, axes)

    write_dataframe(test_stream, settings.database_url, f"{settings.stream_table}_synthetic", if_exists="replace")
    db_test = read_table(settings.database_url, f"{settings.stream_table}_synthetic")
    db_test["timestamp"] = pd.to_datetime(db_test["timestamp"], utc=True, errors="coerce")
    db_test = db_test.sort_values("timestamp").reset_index(drop=True)
    db_test["elapsed_seconds"] = (db_test["timestamp"] - db_test["timestamp"].min()).dt.total_seconds()
    db_test["total_signal"] = db_test[axes].sum(axis=1, skipna=True)

    scored_test = score_regressions(db_test, models, axes)
    thresholds_df = discover_thresholds(scored_train, axes, settings.duration_threshold_seconds)
    events_df = detect_threshold_events(scored_test, thresholds_df, axes, settings.sample_interval_seconds)

    if not events_df.empty:
        write_dataframe(events_df, settings.database_url, settings.alert_log_table, if_exists="replace")
        events_df.to_csv(settings.alert_log_csv, index=False)

    model_summary.to_csv(settings.output_dir / "regression_summary.csv", index=False)
    thresholds_df.to_csv(settings.output_dir / "thresholds.csv", index=False)
    scored_test.to_csv(settings.output_dir / "synthetic_scored_stream.csv", index=False)

    save_regression_plots(scored_train, scored_test, events_df, axes, settings.output_dir / "plots")
    save_residual_plots(scored_train, axes, settings.output_dir / "plots")

    return {
        "model_summary": model_summary,
        "thresholds": thresholds_df,
        "events": events_df,
        "train_rows": len(train_df),
        "test_rows": len(test_df),
        "database_url": settings.database_url,
    }
