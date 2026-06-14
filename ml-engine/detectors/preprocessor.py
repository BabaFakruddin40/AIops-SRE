import pandas as pd
import json
import os

def load_metrics(file_path):
    """Loads metrics from JSONL file into a Pandas DataFrame."""
    data = []
    if not os.path.exists(file_path):
        return pd.DataFrame()

    with open(file_path, 'r') as f:
        for line in f:
            data.append(json.loads(line))

    df = pd.DataFrame(data)
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'], format='ISO8601')
    return df

def get_latest_window(df, window_size="5min"):
    """Returns the most recent window of data."""
    if df.empty:
        return df

    latest_time = df['timestamp'].max()
    start_time = latest_time - pd.Timedelta(window_size)
    return df[df['timestamp'] >= start_time]
