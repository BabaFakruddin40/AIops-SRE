import pandas as pd
from .log_analyzer import LogAnalyzer

class RCACorrelator:
    def __init__(self, metrics_file, logs_file):
        self.metrics_file = metrics_file
        self.logs_file = logs_file
        self.log_analyzer = LogAnalyzer(logs_file)

    def perform_rca(self, anomaly_time, service):
        """
        Performs root cause analysis for a detected anomaly.
        """
        # Define window for analysis: 5 minutes before and after the anomaly
        start_time = anomaly_time - pd.Timedelta(minutes=5)
        end_time = anomaly_time + pd.Timedelta(minutes=1)

        # 1. Check logs for the specific service
        log_summary = self.log_analyzer.analyze_logs(start_time, end_time, service)

        # 2. Simple Causal Reasoning
        # In a real system, we'd check dependencies. Here we check if other services had spikes.
        # For demonstration, we map common error keywords to a high-level root cause.

        root_cause = "Unknown"
        if "CPU High" in log_summary or "ResourceExhausted" in log_summary:
            root_cause = "CPU Exhaustion / High Load"
        elif "OutOfMemoryError" in log_summary:
            root_cause = "Memory Leak / OOM"
        elif "ConnectionTimeout" in log_summary or "Database Unavailable" in log_summary:
            root_cause = "Database Connectivity Issue"
        elif "Slow Query" in log_summary:
            root_cause = "Unoptimized Database Query"
        else:
            root_cause = f"General Error: {log_summary}"

        return {
            "service": service,
            "timestamp": anomaly_time.isoformat(),
            "root_cause": root_cause,
            "evidence": log_summary
        }
