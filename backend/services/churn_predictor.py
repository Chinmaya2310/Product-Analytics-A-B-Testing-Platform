"""Churn Prediction Service — Logistic Regression, Random Forest, XGBoost."""
import numpy as np
import pandas as pd
from typing import Dict, Any, List
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score
import xgboost as xgb


class ChurnPredictor:
    FEATURE_COLS = ["days_since_last_event","event_count_30d","purchase_count_90d","session_count_7d","avg_daily_events"]

    def __init__(self):
        self.models = {}
        self.scaler = StandardScaler()
        self.is_trained = False

    def _synthetic_features(self, n=2000):
        rng = np.random.default_rng(42)
        churned = rng.integers(0, 2, n)
        return pd.DataFrame({
            "user_id": [f"user_{i}" for i in range(n)],
            "days_since_last_event": np.where(churned, rng.integers(30, 120, n), rng.integers(0, 15, n)),
            "event_count_30d": np.where(churned, rng.integers(0, 5, n), rng.integers(10, 80, n)),
            "purchase_count_90d": np.where(churned, rng.integers(0, 2, n), rng.integers(1, 10, n)),
            "session_count_7d": np.where(churned, rng.integers(0, 2, n), rng.integers(3, 20, n)),
            "avg_daily_events": np.where(churned, rng.uniform(0, 1, n), rng.uniform(2, 15, n)),
            "churned": churned,
        })

    def train(self, db_session=None) -> Dict[str, Any]:
        df = self._synthetic_features()
        X = df[self.FEATURE_COLS].values
        y = df["churned"].values
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
        X_train_sc = self.scaler.fit_transform(X_train)
        X_test_sc = self.scaler.transform(X_test)
        configs = {
            "logistic_regression": LogisticRegression(max_iter=1000, random_state=42),
            "random_forest": RandomForestClassifier(n_estimators=100, random_state=42),
            "xgboost": xgb.XGBClassifier(n_estimators=100, learning_rate=0.1, use_label_encoder=False, eval_metric="logloss", random_state=42),
        }
        metrics = {}
        for name, model in configs.items():
            X_tr = X_train_sc if name == "logistic_regression" else X_train
            X_te = X_test_sc if name == "logistic_regression" else X_test
            model.fit(X_tr, y_train)
            auc = roc_auc_score(y_test, model.predict_proba(X_te)[:, 1])
            self.models[name] = model
            metrics[name] = {"auc_roc": round(auc, 4)}
        self.is_trained = True
        return {"status": "trained", "training_size": len(X_train), "metrics": metrics}

    def predict(self, features: Dict[str, float], model_name: str = "xgboost") -> Dict[str, Any]:
        if not self.is_trained:
            self.train()
        X = np.array([[features.get(f, 0) for f in self.FEATURE_COLS]])
        if model_name == "logistic_regression":
            X = self.scaler.transform(X)
        model = self.models.get(model_name)
        if model is None:
            return {"error": f"Model '{model_name}' not found"}
        proba = model.predict_proba(X)[0][1]
        risk_level = "high" if proba > 0.7 else "medium" if proba > 0.4 else "low"
        return {"churn_probability": round(float(proba), 4), "risk_level": risk_level, "model_used": model_name, "features": features}

    def predict_batch(self, user_features: List[Dict]) -> List[Dict]:
        return [self.predict(f) for f in user_features]


_predictor = None

def get_predictor() -> ChurnPredictor:
    global _predictor
    if _predictor is None:
        _predictor = ChurnPredictor()
    return _predictor
