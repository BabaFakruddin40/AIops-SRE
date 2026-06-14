import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

class AnomalyDetector:
    def __init__(self, contamination=0.05):
        """
        contamination: Expected proportion of outliers in the data set.
        """
        self.model = IsolationForest(contamination=contamination, random_state=42)

    def fit_predict(self, df):
        """
        Fits the model on the provided DataFrame and predicts anomalies.
        Returns a list of anomalies (True/False).
        """
        if df.empty:
            return []

        # We only care about the numerical metrics
        metrics = df.select_dtypes(include=[np.number])

        if metrics.empty:
            return []

        # Fit and predict: -1 for outliers, 1 for inliers
        preds = self.model.fit_predict(metrics)
        return preds == -1

    def detect_service_anomalies(self, df):
        """
        Analyzes the dataframe and identifies which services are exhibiting anomalous behavior.
        """
        results = {}
        services = df['service'].unique() if 'service' in df.columns else []

        if len(services) > 0:
            for service in services:
                service_df = df[df['service'] == service].select_dtypes(include=[np.number])
                if not service_df.empty:
                    anomalies = self.fit_predict(service_df)
                    if any(anomalies):
                        results[service] = "Anomaly detected in metrics"

        return results
