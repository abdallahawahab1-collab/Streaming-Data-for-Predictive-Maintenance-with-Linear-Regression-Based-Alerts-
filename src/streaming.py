from __future__ import annotations
import pandas as pd

class StreamingSimulator:
    def __init__(self, stream_df: pd.DataFrame, sleep_seconds: float = 0.0):
        self.stream_df = stream_df.reset_index(drop=True)
        self.sleep_seconds = sleep_seconds
        self.pointer = 0

    def __iter__(self):
        return self

    def __next__(self) -> pd.Series:
        if self.pointer >= len(self.stream_df):
            raise StopIteration
        row = self.stream_df.iloc[self.pointer]
        self.pointer += 1
        return row
