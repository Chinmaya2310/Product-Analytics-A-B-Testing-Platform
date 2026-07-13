"""Tests for A/B testing engine."""
import pytest
from unittest.mock import MagicMock, patch
from backend.core.ab_engine import ABTestingEngine
from backend.core.stats import two_proportion_z_test, calculate_sample_size


class TestVariantAssignment:

    def setup_method(self):
        self.engine = ABTestingEngine()

    def test_deterministic_assignment(self):
        """Same user+experiment always gets the same variant."""
        result1 = self.engine._bucket_to_variant(
            0.3,
            [{"name": "control", "weight": 0.5}, {"name": "treatment", "weight": 0.5}]
        )
        result2 = self.engine._bucket_to_variant(
            0.3,
            [{"name": "control", "weight": 0.5}, {"name": "treatment", "weight": 0.5}]
        )
        assert result1 == result2

    def test_bucket_low_goes_to_control(self):
        variants = [{"name": "control", "weight": 0.5}, {"name": "treatment", "weight": 0.5}]
        assert self.engine._bucket_to_variant(0.1, variants) == "control"

    def test_bucket_high_goes_to_treatment(self):
        variants = [{"name": "control", "weight": 0.5}, {"name": "treatment", "weight": 0.5}]
        assert self.engine._bucket_to_variant(0.9, variants) == "treatment"

    def test_unequal_weights(self):
        variants = [
            {"name": "control", "weight": 0.8},
            {"name": "treatment", "weight": 0.2}
        ]
        # bucket 0.5 should be in control (weight 0.8)
        assert self.engine._bucket_to_variant(0.5, variants) == "control"
        # bucket 0.9 should be in treatment (0.8 < 0.9 < 1.0)
        assert self.engine._bucket_to_variant(0.9, variants) == "treatment"

    def test_three_variants(self):
        variants = [
            {"name": "control", "weight": 0.34},
            {"name": "treatment_a", "weight": 0.33},
            {"name": "treatment_b", "weight": 0.33},
        ]
        assert self.engine._bucket_to_variant(0.1, variants) == "control"
        assert self.engine._bucket_to_variant(0.5, variants) == "treatment_a"
        assert self.engine._bucket_to_variant(0.8, variants) == "treatment_b"

    def test_fallback_to_last_variant(self):
        """If weights don't quite sum to 1, fallback to last variant."""
        variants = [{"name": "control", "weight": 0.4}, {"name": "treatment", "weight": 0.4}]
        # bucket 0.99 exceeds cumulative 0.8, fallback to last
        result = self.engine._bucket_to_variant(0.99, variants)
        assert result == "treatment"

    def test_assign_variant_experiment_not_found(self):
        db = MagicMock()
        db.query.return_value.filter.return_value.first.return_value = None
        result = self.engine.assign_variant(db, "nonexistent_exp", "user_1")
        assert "error" in result

    def test_assign_variant_not_running(self):
        mock_exp = MagicMock()
        mock_exp.status = "draft"
        db = MagicMock()
        db.query.return_value.filter.return_value.first.return_value = mock_exp
        result = self.engine.assign_variant(db, "exp_1", "user_1")
        assert "error" in result
        assert "not running" in result["error"]

    def test_assign_variant_existing_returns_same(self):
        """Existing assignment returns without creating a new one."""
        mock_assignment = MagicMock()
        mock_assignment.variant = "control"
        mock_assignment.assigned_at.isoformat.return_value = "2024-01-01T00:00:00"

        mock_exp = MagicMock()
        mock_exp.status = "running"

        db = MagicMock()
        # First query returns experiment, second returns existing assignment
        db.query.return_value.filter.return_value.first.side_effect = [
            mock_exp, mock_assignment
        ]
        result = self.engine.assign_variant(db, "exp_1", "user_1")
        assert result["variant"] == "control"
        assert result["is_new"] is False

    def test_record_conversion_no_assignment(self):
        db = MagicMock()
        db.query.return_value.filter.return_value.filter.return_value.first.return_value = None
        result = self.engine.record_conversion(db, "exp_1", "user_1")
        assert "error" in result

    def test_sample_size_output(self):
        result = self.engine.get_required_sample_size(0.10, 0.02, 0.05, 0.80)
        assert "sample_size_per_variant" in result
        assert "total_sample_size" in result
        assert result["total_sample_size"] == result["sample_size_per_variant"] * 2
        assert result["sample_size_per_variant"] > 0


class TestStatisticalIntegration:

    def test_lift_calculation_is_relative(self):
        result = two_proportion_z_test(100, 1000, 200, 1000)
        # Control rate: 10%, Treatment rate: 20% → relative lift = 100%
        assert abs(result["relative_lift"] - 1.0) < 0.01

    def test_sample_size_with_high_power(self):
        n_80 = calculate_sample_size(0.10, 0.02, power=0.80)
        n_90 = calculate_sample_size(0.10, 0.02, power=0.90)
        assert n_90 > n_80

    def test_two_sided_p_value_range(self):
        result = two_proportion_z_test(50, 500, 75, 500)
        assert 0 <= result["p_value"] <= 1

    def test_confidence_interval_ordering(self):
        result = two_proportion_z_test(100, 1000, 150, 1000)
        ci = result["confidence_interval"]
        assert ci[0] < ci[1]
