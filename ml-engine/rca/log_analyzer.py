import pandas as pd
import json
import os
from collections import Counter

class LogAnalyzer:
    def __init__(self, logs_file):
        self.logs_file = logs_file

    def analyze_logs(self, start_time, end_time, service=None):
        """
        Analyzes logs in the given time window and returns the most frequent error patterns.
        """
        errors = []
        if not os.path.exists(self.logs_file):
            return "No logs available"

        with open(self.logs_file, 'r') as f:
            for line in f:
                log = json.loads(line)
                ts = pd.to_datetime(log['timestamp'])
                if start_time <= ts <= end_time:
                    if log['level'] == 'ERROR':
                        if service is None or log['service'] == service:
                            errors.append(log['message'])

        if not errors:
            return "No critical errors found in logs"

        # Count occurrences of unique messages
        counts = Counter(errors)
        most_common = counts.most_common(3)

        summary = "Top error patterns: " + ", ".join([f"{msg} ({count})" for msg, count in most_common])
        return summary
