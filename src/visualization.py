from __future__ import annotations
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

def save_regression_plots(scored_train_df: pd.DataFrame, scored_test_df: pd.DataFrame, events_df: pd.DataFrame, axes: list[str], output_dir: str | Path) -> None:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for axis in axes:
        fig, ax = plt.subplots(figsize=(12, 5))
        ax.scatter(scored_train_df["elapsed_seconds"], scored_train_df[axis], s=8, alpha=0.35, label="Training data")
        ax.plot(scored_train_df["elapsed_seconds"], scored_train_df[f"{axis}_pred"], linewidth=2, label="Regression line")
        ax.scatter(scored_test_df["elapsed_seconds"], scored_test_df[axis], s=8, alpha=0.25, label="Synthetic test")
        axis_events = events_df[events_df["axis"] == axis]
        if not axis_events.empty:
            event_points = scored_test_df.merge(
                axis_events[["start_timestamp", "severity", "duration_seconds"]],
                left_on="timestamp",
                right_on="start_timestamp",
                how="inner",
            )
            if not event_points.empty:
                ax.scatter(event_points["elapsed_seconds"], event_points[axis], marker="x", s=80, label="Event start")
                for _, row in event_points.iterrows():
                    ax.annotate(f"{row['severity']} ({row['duration_seconds']:.1f}s)", (row["elapsed_seconds"], row[axis]), textcoords="offset points", xytext=(0, 8), ha="center")
        ax.set_title(f"{axis}: Time vs current with regression and event markers")
        ax.set_xlabel("Elapsed seconds")
        ax.set_ylabel("Current")
        ax.legend()
        fig.tight_layout()
        fig.savefig(output_dir / f"{axis.replace('#', '').replace(' ', '_').lower()}_regression.png")
        plt.close(fig)

def save_residual_plots(scored_train_df: pd.DataFrame, axes: list[str], output_dir: str | Path) -> None:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for axis in axes:
        resid_col = f"{axis}_residual"
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.hist(scored_train_df[resid_col], bins=40)
        ax.set_title(f"{axis}: residual histogram")
        ax.set_xlabel("Residual")
        ax.set_ylabel("Count")
        fig.tight_layout()
        fig.savefig(output_dir / f"{axis.replace('#', '').replace(' ', '_').lower()}_residual_hist.png")
        plt.close(fig)

        fig, ax = plt.subplots(figsize=(10, 4))
        ax.boxplot(scored_train_df[resid_col].dropna())
        ax.set_title(f"{axis}: residual boxplot")
        ax.set_ylabel("Residual")
        fig.tight_layout()
        fig.savefig(output_dir / f"{axis.replace('#', '').replace(' ', '_').lower()}_residual_box.png")
        plt.close(fig)
