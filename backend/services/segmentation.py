"""Customer Segmentation — K-Means on RFM features."""
import numpy as np
import pandas as pd
from typing import Dict, Any, List
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

SEGMENT_LABELS = {0: "Power Users", 1: "Casual Users", 2: "At-Risk Users", 3: "New Users"}


class SegmentationService:
    def __init__(self, n_segments=4):
        self.n_segments = n_segments
        self.model = KMeans(n_clusters=n_segments, random_state=42, n_init=10)
        self.scaler = StandardScaler()
        self.is_fitted = False

    def _synthetic_rfm(self, n=500):
        rng = np.random.default_rng(42)
        q = n // 4
        frames = [
            pd.DataFrame({"user_id": [f"pu_{i}" for i in range(q)], "recency_days": rng.integers(0, 5, q), "frequency": rng.integers(40, 100, q), "monetary": rng.uniform(200, 1000, q)}),
            pd.DataFrame({"user_id": [f"cu_{i}" for i in range(q)], "recency_days": rng.integers(5, 20, q), "frequency": rng.integers(5, 20, q), "monetary": rng.uniform(20, 100, q)}),
            pd.DataFrame({"user_id": [f"ar_{i}" for i in range(q)], "recency_days": rng.integers(30, 90, q), "frequency": rng.integers(1, 10, q), "monetary": rng.uniform(5, 50, q)}),
            pd.DataFrame({"user_id": [f"nu_{i}" for i in range(q)], "recency_days": rng.integers(0, 3, q), "frequency": rng.integers(1, 5, q), "monetary": rng.uniform(0, 30, q)}),
        ]
        return pd.concat(frames, ignore_index=True)

    def fit(self, df=None):
        if df is None: df = self._synthetic_rfm()
        scaled = self.scaler.fit_transform(df[["recency_days","frequency","monetary"]].values)
        self.model.fit(scaled)
        self.is_fitted = True
        return self

    def segment_users(self, user_data: List[Dict]) -> List[Dict]:
        if not self.is_fitted: self.fit()
        df = pd.DataFrame(user_data)
        scaled = self.scaler.transform(df[["recency_days","frequency","monetary"]].values)
        labels = self.model.predict(scaled)
        centroids = self.scaler.inverse_transform(self.model.cluster_centers_)
        cdf = pd.DataFrame(centroids, columns=["recency_days","frequency","monetary"])
        cdf["cluster"] = range(self.n_segments)
        cdf["score"] = -cdf["recency_days"] + cdf["frequency"] * 2 + cdf["monetary"] / 10
        rank_order = cdf.sort_values("score", ascending=False)["cluster"].tolist()
        label_map = {cluster: list(SEGMENT_LABELS.values())[i] for i, cluster in enumerate(rank_order)}
        return [{**row, "segment_id": int(labels[i]), "segment_name": label_map.get(int(labels[i]), "Unknown")} for i, row in enumerate(user_data)]

    def get_segment_summary(self, user_data=None):
        if user_data is None: user_data = self._synthetic_rfm().to_dict("records")
        segmented = self.segment_users(user_data)
        df = pd.DataFrame(segmented)
        summary = {}
        for name, group in df.groupby("segment_name"):
            summary[name] = {"user_count": len(group), "avg_recency_days": round(group["recency_days"].mean(), 1), "avg_frequency": round(group["frequency"].mean(), 1), "avg_monetary": round(group["monetary"].mean(), 2)}
        return {"segments": summary, "total_users": len(user_data)}


_service = None

def get_segmentation_service():
    global _service
    if _service is None: _service = SegmentationService()
    return _service
