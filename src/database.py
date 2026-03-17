from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import sqlite3
from urllib.parse import urlparse

import pandas as pd


def _is_sqlite(database_url: str) -> bool:
    return database_url.startswith("sqlite:///")


def _sqlite_path(database_url: str) -> str:
    return database_url.replace("sqlite:///", "", 1)


@contextmanager
def db_connection(database_url: str):
    if _is_sqlite(database_url):
        path = _sqlite_path(database_url)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(path)
        try:
            yield conn
        finally:
            conn.close()
    else:
        try:
            import psycopg2
        except Exception as exc:
            raise RuntimeError(
                "PostgreSQL/Neon mode requires psycopg2-binary. "
                "Install dependencies from requirements.txt and set DATABASE_URL."
            ) from exc
        parsed = urlparse(database_url.replace("+psycopg2", ""))
        conn = psycopg2.connect(
            dbname=parsed.path.lstrip("/"),
            user=parsed.username,
            password=parsed.password,
            host=parsed.hostname,
            port=parsed.port or 5432,
            sslmode="require",
        )
        try:
            yield conn
        finally:
            conn.close()


def initialize_database(database_url: str, stream_table: str = "robot_stream", events_table: str = "maintenance_events") -> None:
    if _is_sqlite(database_url):
        stream_sql = f'''
        CREATE TABLE IF NOT EXISTS {stream_table} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            robot_id TEXT NOT NULL,
            trait TEXT,
            timestamp TEXT NOT NULL,
            elapsed_seconds REAL,
            "Axis #1" REAL, "Axis #2" REAL, "Axis #3" REAL, "Axis #4" REAL,
            "Axis #5" REAL, "Axis #6" REAL, "Axis #7" REAL, "Axis #8" REAL,
            total_signal REAL
        )'''
        events_sql = f'''
        CREATE TABLE IF NOT EXISTS {events_table} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_timestamp TEXT NOT NULL,
            axis TEXT NOT NULL,
            severity TEXT NOT NULL,
            duration_seconds REAL NOT NULL,
            deviation REAL NOT NULL,
            threshold_value REAL NOT NULL,
            start_timestamp TEXT NOT NULL,
            end_timestamp TEXT NOT NULL
        )'''
    else:
        stream_sql = f'''
        CREATE TABLE IF NOT EXISTS {stream_table} (
            id SERIAL PRIMARY KEY,
            robot_id TEXT NOT NULL,
            trait TEXT,
            timestamp TIMESTAMPTZ NOT NULL,
            elapsed_seconds DOUBLE PRECISION,
            "Axis #1" DOUBLE PRECISION, "Axis #2" DOUBLE PRECISION, "Axis #3" DOUBLE PRECISION, "Axis #4" DOUBLE PRECISION,
            "Axis #5" DOUBLE PRECISION, "Axis #6" DOUBLE PRECISION, "Axis #7" DOUBLE PRECISION, "Axis #8" DOUBLE PRECISION,
            total_signal DOUBLE PRECISION
        )'''
        events_sql = f'''
        CREATE TABLE IF NOT EXISTS {events_table} (
            id SERIAL PRIMARY KEY,
            event_timestamp TIMESTAMPTZ NOT NULL,
            axis TEXT NOT NULL,
            severity TEXT NOT NULL,
            duration_seconds DOUBLE PRECISION NOT NULL,
            deviation DOUBLE PRECISION NOT NULL,
            threshold_value DOUBLE PRECISION NOT NULL,
            start_timestamp TIMESTAMPTZ NOT NULL,
            end_timestamp TIMESTAMPTZ NOT NULL
        )'''
    with db_connection(database_url) as conn:
        cur = conn.cursor()
        cur.execute(stream_sql)
        cur.execute(events_sql)
        conn.commit()


def write_dataframe(df: pd.DataFrame, database_url: str, table_name: str, if_exists: str = "append") -> None:
    with db_connection(database_url) as conn:
        df.to_sql(table_name, conn, if_exists=if_exists, index=False)


def read_table(database_url: str, table_name: str) -> pd.DataFrame:
    with db_connection(database_url) as conn:
        return pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
