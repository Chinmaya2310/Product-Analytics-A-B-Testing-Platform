"""Tests for analytics engine and statistical functions."""
import pytest
from backend.core.stats import two_proportion_z_test, wilson_confidence_interval, calculate_sample_size
from backend.core.analytics_engine import AnalyticsEngine


class TestStatisticalFunctions:
    def test_z_test_significant(self):
        result = two_proportion_z_test(100, 1000, 150, 1000)
        assert result["is_significant"] is True
        assert result["p_value"] < 0.05
        assert result["relative_lift"] > 0

    def test_z_test_not_significant(self):
        result = two_proportion_z_test(100, 1000, 102, 1000)
        assert result["is_significant"] is False

    def test_z_test_zero_visitors(self):
        result = two_proportion_z_test(0, 0, 10, 100)
        assert "error" in result

    def test_wilson_interval_basic(self):
        lo, hi = wilson_confidence_interval(50, 100)
        assert 0.40 < lo < 0.50
        assert 0.50 < hi < 0.60

    def test_wilson_interval_zero_trials(self):
        assert wilson_confidence_interval(0, 0) == (0.0, 0.0)

    def test_sample_size_positive(self):
        n = calculate_sample_size(0.10, 0.02)
        assert n > 0

    def test_sample_size_larger_mde_smaller_n(self):
        n1 = calculate_sample_size(0.10, 0.02)
        n2 = calculate_sample_size(0.10, 0.05)
        assert n1 > n2

    def test_sample_size_lower_alpha_larger_n(self):
        n05 = calculate_sample_size(0.10, 0.02, alpha=0.05)
        n01 = calculate_sample_size(0.10, 0.02, alpha=0.01)
        assert n01 > n05

    def test_ci_contains_true_diff(self):
        result = two_proportion_z_test(100, 1000, 150, 1000)
        ci = result["confidence_interval"]
        true_diff = 0.15 - 0.10
        assert ci[0] < true_diff < ci[1]

    def test_lift_is_relative(self):
        result = two_proportion_z_test(100, 1000, 200, 1000)
        assert abs(result["relative_lift"] - 1.0) < 0.01

    def test_p_value_range(self):
        result = two_proportion_z_test(50, 500, 75, 500)
        assert 0 <= result["p_value"] <= 1


class TestAnalyticsEngine:
    def test_mock_retention_matrix_structure(self):
        engine = AnalyticsEngine()
        result = engine._mock_retention_matrix(4)
        assert "matrix" in result
        assert len(result["matrix"]) == 4
        for data in result["matrix"].values():
            assert data[0] == 100

    def test_engine_has_required_methods(self):
        engine = AnalyticsEngine()
        assert hasattr(engine, "get_funnel")
        assert hasattr(engine, "get_retention_matrix")
        assert hasattr(engine, "get_kpi_snapshot")
        assert hasattr(engine, "get_cohort_revenue")
