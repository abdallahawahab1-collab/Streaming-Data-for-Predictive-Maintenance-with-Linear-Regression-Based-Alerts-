from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import os

@dataclass
class Settings:
    project_root: Path
    training_csv: Path
    synthetic_csv: Path
    database_url: str
    output_dir: Path
    alert_log_csv: Path
    alert_log_table: str = "maintenance_events"
    stream_table: str = "robot_stream"
    sample_interval_seconds: float = 1.891
    duration_threshold_seconds: float = 4.0

def get_settings(project_root: str | Path | None = None) -> Settings:
    root = Path(project_root) if project_root else Path(__file__).resolve().parents[1]
    database_url = os.getenv("DATABASE_URL", f"sqlite:///{(root / 'output' / 'lab_stream.db').as_posix()}")
    return Settings(
        project_root=root,
        training_csv=root / "data" / "RMBR4-2_export_test.csv",
        synthetic_csv=root / "data" / "synthetic_stream_test.csv",
        database_url=database_url,
        output_dir=root / "output",
        alert_log_csv=root / "output" / "maintenance_events.csv",
    )
