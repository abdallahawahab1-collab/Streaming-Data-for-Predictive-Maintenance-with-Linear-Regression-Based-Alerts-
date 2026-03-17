from __future__ import annotations
from pathlib import Path
import pandas as pd

def load_robot_csv(csv_path: str | Path, axis_limit: int = 8) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    axis_cols = [f"Axis #{i}" for i in range(1, axis_limit + 1)]
    for col in axis_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["timestamp"] = pd.to_datetime(df["Time"], utc=True, errors="coerce")
    df = df.dropna(subset=["timestamp"]).sort_values("timestamp").reset_index(drop=True)
    df["elapsed_seconds"] = (df["timestamp"] - df["timestamp"].min()).dt.total_seconds()
    df["total_signal"] = df[axis_cols].sum(axis=1, skipna=True)
    return df

def build_stream_rows(df: pd.DataFrame, axis_limit: int = 8) -> pd.DataFrame:
    axis_cols = [f"Axis #{i}" for i in range(1, axis_limit + 1)]
    stream_df = df[["Trait", "timestamp", "elapsed_seconds"] + axis_cols + ["total_signal"]].copy()
    stream_df.insert(0, "robot_id", "robot_01")
    stream_df = stream_df.rename(columns={"Trait": "trait"})
    stream_df["timestamp"] = stream_df["timestamp"].dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    return stream_df
