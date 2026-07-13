"""
Integration tests for FastAPI endpoints.
Uses TestClient (no real DB needed — SQLite in-memory via override).
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import patch

from backend.main import app
from backend.database import get_db, Base

# In-memory SQLite for testing
TEST_DB_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="module")
def client():
    return TestClient(app)


# ------------------------------------------------------------------ #
#  Health                                                              #
# ------------------------------------------------------------------ #

class TestHealth:

    def test_root(self, client):
        r = client.get("/")
        assert r.status_code == 200
        assert r.json()["status"] == "running"

    def test_health(self, client):
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "healthy"


# ------------------------------------------------------------------ #
#  Event Tracking                                                      #
# ------------------------------------------------------------------ #

class TestEventTracking:

    def test_track_single_event(self, client):
        r = client.post("/api/events/track", json={
            "user_id": "test_user_1",
            "event_type": "signup",
            "properties": {"source": "test"},
            "platform": "web",
        })
        assert r.status_code == 200
        data = r.json()
        assert "event_id" in data
        assert data["status"] == "tracked"

    def test_track_purchase_event(self, client):
        r = client.post("/api/events/track", json={
            "user_id": "test_user_1",
            "event_type": "purchase",
            "properties": {"amount": 49.99, "currency": "USD"},
        })
        assert r.status_code == 200

    def test_batch_track(self, client):
        events = [
            {"user_id": f"user_{i}", "event_type": "page_view", "properties": {}}
            for i in range(5)
        ]
        r = client.post("/api/events/batch", json={"events": events})
        assert r.status_code == 200
        assert r.json()["tracked"] == 5

    def test_get_user_events(self, client):
        r = client.get("/api/events/user/test_user_1")
        assert r.status_code == 200
        data = r.json()
        assert "events" in data
        assert data["user_id"] == "test_user_1"
        assert len(data["events"]) >= 1

    def test_get_user_events_filtered(self, client):
        r = client.get("/api/events/user/test_user_1?event_type=purchase")
        assert r.status_code == 200
        events = r.json()["events"]
        assert all(e["event_type"] == "purchase" for e in events)


# ------------------------------------------------------------------ #
#  Analytics                                                           #
# ------------------------------------------------------------------ #

class TestAnalyticsEndpoints:

    def test_kpis(self, client):
        r = client.get("/api/analytics/kpis")
        assert r.status_code == 200
        data = r.json()
        assert "dau" in data
        assert "mau" in data
        assert "generated_at" in data

    def test_kpi_trend(self, client):
        r = client.get("/api/analytics/kpis/trend?days=7")
        assert r.status_code == 200
        assert "trend" in r.json()

    def test_event_breakdown(self, client):
        r = client.get("/api/analytics/kpis/events?days=7")
        assert r.status_code == 200

    def test_funnel(self, client):
        r = client.get("/api/analytics/funnel?steps=signup&steps=purchase")
        assert r.status_code == 200
        data = r.json()
        assert "steps" in data

    def test_retention(self, client):
        r = client.get("/api/analytics/retention?cohort_weeks=4")
        assert r.status_code == 200
        assert "matrix" in r.json()


# ------------------------------------------------------------------ #
#  A/B Experiments                                                     #
# ------------------------------------------------------------------ #

class TestExperiments:

    EXP_ID = None

    def test_create_experiment(self, client):
        r = client.post("/api/experiments/create", json={
            "name": "Test Button Color",
            "description": "Red vs Blue CTA",
            "variants": [
                {"name": "blue_button", "weight": 0.5},
                {"name": "red_button", "weight": 0.5},
            ],
            "primary_metric": "signup",
            "significance_level": 0.05,
            "power": 0.80,
            "minimum_detectable_effect": 0.02,
            "baseline_rate": 0.10,
        })
        assert r.status_code == 200
        data = r.json()
        assert "experiment_id" in data
        assert data["status"] == "draft"
        assert data["required_sample_size_per_variant"] > 0
        TestExperiments.EXP_ID = data["experiment_id"]

    def test_create_experiment_invalid_weights(self, client):
        r = client.post("/api/experiments/create", json={
            "name": "Bad Weights",
            "variants": [
                {"name": "control", "weight": 0.3},
                {"name": "treatment", "weight": 0.3},
            ],
            "primary_metric": "purchase",
            "baseline_rate": 0.10,
            "minimum_detectable_effect": 0.02,
        })
        assert r.status_code == 400

    def test_start_experiment(self, client):
        exp_id = TestExperiments.EXP_ID
        r = client.post(f"/api/experiments/{exp_id}/start")
        assert r.status_code == 200
        assert r.json()["status"] == "running"

    def test_assign_user(self, client):
        exp_id = TestExperiments.EXP_ID
        r = client.post(f"/api/experiments/{exp_id}/assign", json={"user_id": "user_abc"})
        assert r.status_code == 200
        data = r.json()
        assert "variant" in data
        assert data["variant"] in ["blue_button", "red_button"]

    def test_assign_same_user_is_idempotent(self, client):
        exp_id = TestExperiments.EXP_ID
        r1 = client.post(f"/api/experiments/{exp_id}/assign", json={"user_id": "user_abc"})
        r2 = client.post(f"/api/experiments/{exp_id}/assign", json={"user_id": "user_abc"})
        assert r1.json()["variant"] == r2.json()["variant"]

    def test_record_conversion(self, client):
        exp_id = TestExperiments.EXP_ID
        r = client.post(f"/api/experiments/{exp_id}/convert", json={
            "user_id": "user_abc",
            "value": 29.99
        })
        assert r.status_code == 200
        assert r.json()["converted"] is True

    def test_get_experiment(self, client):
        r = client.get(f"/api/experiments/{TestExperiments.EXP_ID}")
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "running"
        assert len(data["variants"]) == 2

    def test_get_results(self, client):
        r = client.get(f"/api/experiments/{TestExperiments.EXP_ID}/results")
        assert r.status_code == 200
        data = r.json()
        assert "variant_stats" in data

    def test_list_experiments(self, client):
        r = client.get("/api/experiments/")
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_sample_size_tool(self, client):
        r = client.get("/api/experiments/tools/sample-size?baseline_rate=0.10&mde=0.02")
        assert r.status_code == 200
        data = r.json()
        assert data["sample_size_per_variant"] > 0
        assert data["total_sample_size"] == data["sample_size_per_variant"] * 2

    def test_experiment_not_found(self, client):
        r = client.get("/api/experiments/nonexistent_id")
        assert r.status_code == 404


# ------------------------------------------------------------------ #
#  ML Endpoints                                                        #
# ------------------------------------------------------------------ #

class TestMLEndpoints:

    def test_churn_predict(self, client):
        r = client.post("/api/ml/churn/predict", json={
            "days_since_last_event": 45,
            "event_count_30d": 2,
            "purchase_count_90d": 0,
            "session_count_7d": 0,
            "avg_daily_events": 0.1,
            "model": "xgboost",
        })
        assert r.status_code == 200
        data = r.json()
        assert "churn_probability" in data
        assert 0 <= data["churn_probability"] <= 1
        assert data["risk_level"] in ["low", "medium", "high"]

    def test_churn_predict_low_risk(self, client):
        r = client.post("/api/ml/churn/predict", json={
            "days_since_last_event": 1,
            "event_count_30d": 80,
            "purchase_count_90d": 8,
            "session_count_7d": 15,
            "avg_daily_events": 12.0,
            "model": "random_forest",
        })
        assert r.status_code == 200
        assert r.json()["churn_probability"] < 0.5

    def test_segment_summary(self, client):
        r = client.get("/api/ml/segment/summary")
        assert r.status_code == 200
        data = r.json()
        assert "segments" in data
        assert "total_users" in data

    def test_segment_users(self, client):
        users = [
            {"user_id": "u1", "recency_days": 2, "frequency": 50, "monetary": 500},
            {"user_id": "u2", "recency_days": 60, "frequency": 2, "monetary": 10},
        ]
        r = client.post("/api/ml/segment", json={"users": users})
        assert r.status_code == 200
        segmented = r.json()["segmented_users"]
        assert len(segmented) == 2
        assert all("segment_name" in u for u in segmented)
