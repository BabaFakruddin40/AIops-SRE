from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
from datetime import datetime, timezone

import os

from detectors.preprocessor import load_metrics, get_latest_window
from detectors.isolation_forest import AnomalyDetector
from rca.correlation import RCACorrelator

app = FastAPI()

# Configuration
METRICS_FILE = os.path.join(os.path.dirname(__file__), "../data-generator/metrics.jsonl")
LOGS_FILE = os.path.join(os.path.dirname(__file__), "../data-generator/logs.jsonl")

detector = AnomalyDetector()
correlator = RCACorrelator(METRICS_FILE, LOGS_FILE)

class AnomalyRequest(BaseModel):
    service: str

@app.get("/detect")
async def detect_anomalies():
    """
    Checks for anomalies across all services using the latest window of data.
    """
    df = load_metrics(METRICS_FILE)
    if df.empty:
        raise HTTPException(status_code=404, detail="No metrics data found")

    window_df = get_latest_window(df)
    anomalies = detector.detect_service_anomalies(window_df)

    return {
        "status": "success",
        "anomalies": anomalies,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@app.get("/rca")
async def perform_rca(service: str, timestamp: str):
    """
    Performs Root Cause Analysis for a specific service and timestamp.
    """
    try:
        anomaly_time = pd.to_datetime(timestamp)
        result = correlator.perform_rca(anomaly_time, service)
        return {"status": "success", "rca": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
