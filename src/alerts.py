from __future__ import annotations
import pandas as pd

def detect_threshold_events(scored_df: pd.DataFrame, thresholds_df: pd.DataFrame, axes: list[str], sample_interval_seconds: float) -> pd.DataFrame:
    events = []
    for axis in axes:
        pos_col = f"{axis}_positive_residual"
        axis_thresholds = thresholds_df.loc[thresholds_df["axis"] == axis].iloc[0]
        for severity, threshold_value in [("Alert", axis_thresholds["MinC"]), ("Error", axis_thresholds["MaxC"])]:
            active = scored_df[pos_col] >= float(threshold_value)
            start_idx = None
            for idx, flag in enumerate(active.tolist()):
                if flag and start_idx is None:
                    start_idx = idx
                elif not flag and start_idx is not None:
                    end_idx = idx - 1
                    duration = (
                        pd.to_datetime(scored_df.iloc[end_idx]["timestamp"]) -
                        pd.to_datetime(scored_df.iloc[start_idx]["timestamp"])
                    ).total_seconds() + sample_interval_seconds
                    if duration >= float(axis_thresholds["T_seconds"]):
                        segment = scored_df.iloc[start_idx:end_idx + 1]
                        events.append({
                            "event_timestamp": segment.iloc[0]["timestamp"],
                            "axis": axis,
                            "severity": severity,
                            "duration_seconds": round(float(duration), 3),
                            "deviation": float(segment[pos_col].max()),
                            "threshold_value": float(threshold_value),
                            "start_timestamp": segment.iloc[0]["timestamp"],
                            "end_timestamp": segment.iloc[-1]["timestamp"],
                        })
                    start_idx = None
            if start_idx is not None:
                end_idx = len(scored_df) - 1
                duration = (
                    pd.to_datetime(scored_df.iloc[end_idx]["timestamp"]) -
                    pd.to_datetime(scored_df.iloc[start_idx]["timestamp"])
                ).total_seconds() + sample_interval_seconds
                if duration >= float(axis_thresholds["T_seconds"]):
                    segment = scored_df.iloc[start_idx:end_idx + 1]
                    events.append({
                        "event_timestamp": segment.iloc[0]["timestamp"],
                        "axis": axis,
                        "severity": severity,
                        "duration_seconds": round(float(duration), 3),
                        "deviation": float(segment[pos_col].max()),
                        "threshold_value": float(threshold_value),
                        "start_timestamp": segment.iloc[0]["timestamp"],
                        "end_timestamp": segment.iloc[-1]["timestamp"],
                    })
    if not events:
        return pd.DataFrame(columns=["event_timestamp", "axis", "severity", "duration_seconds", "deviation", "threshold_value", "start_timestamp", "end_timestamp"])
    return pd.DataFrame(events).sort_values(["event_timestamp", "axis", "severity"]).reset_index(drop=True)
