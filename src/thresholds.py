from __future__ import annotations
import pandas as pd

def discover_thresholds(scored_train_df: pd.DataFrame, axes: list[str], duration_threshold_seconds: float) -> pd.DataFrame:
    rows = []
    for axis in axes:
        pos_col = f"{axis}_positive_residual"
        positive_std = float(scored_train_df[pos_col].std())
        minc = max(float(scored_train_df[pos_col].quantile(0.95)), 2.0 * positive_std)
        maxc = max(float(scored_train_df[pos_col].quantile(0.99)), 3.0 * positive_std)
        rows.append({
            "axis": axis,
            "MinC": minc,
            "MaxC": maxc,
            "T_seconds": float(duration_threshold_seconds),
        })
    return pd.DataFrame(rows)
