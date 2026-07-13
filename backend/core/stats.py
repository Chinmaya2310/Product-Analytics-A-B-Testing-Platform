"""Statistical utilities for A/B testing."""
import math
from typing import Tuple, Dict, Any
from scipy import stats
import numpy as np


def two_proportion_z_test(conversions_a, visitors_a, conversions_b, visitors_b, alpha=0.05):
    if visitors_a == 0 or visitors_b == 0:
        return {"error": "Cannot test with zero visitors"}
    rate_a = conversions_a / visitors_a
    rate_b = conversions_b / visitors_b
    p_pool = (conversions_a + conversions_b) / (visitors_a + visitors_b)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / visitors_a + 1 / visitors_b))
    if se == 0:
        return {"error": "Standard error is zero"}
    z_score = (rate_b - rate_a) / se
    p_value = 2 * (1 - stats.norm.cdf(abs(z_score)))
    se_diff = math.sqrt(rate_a * (1 - rate_a) / visitors_a + rate_b * (1 - rate_b) / visitors_b)
    z_crit = stats.norm.ppf(1 - alpha / 2)
    diff = rate_b - rate_a
    ci_lower = diff - z_crit * se_diff
    ci_upper = diff + z_crit * se_diff
    relative_lift = (rate_b - rate_a) / rate_a if rate_a > 0 else 0.0
    return {
        "rate_control": round(rate_a, 4),
        "rate_treatment": round(rate_b, 4),
        "absolute_diff": round(diff, 4),
        "relative_lift": round(relative_lift, 4),
        "z_score": round(z_score, 4),
        "p_value": round(p_value, 6),
        "is_significant": p_value < alpha,
        "confidence_interval": [round(ci_lower, 4), round(ci_upper, 4)],
        "confidence_level": int((1 - alpha) * 100),
    }


def wilson_confidence_interval(successes, trials, confidence=0.95):
    if trials == 0:
        return (0.0, 0.0)
    z = stats.norm.ppf(1 - (1 - confidence) / 2)
    p_hat = successes / trials
    center = (p_hat + z**2 / (2 * trials)) / (1 + z**2 / trials)
    margin = (z * math.sqrt(p_hat * (1 - p_hat) / trials + z**2 / (4 * trials**2))) / (1 + z**2 / trials)
    return (round(max(0, center - margin), 4), round(min(1, center + margin), 4))


def calculate_sample_size(baseline_rate, minimum_detectable_effect, alpha=0.05, power=0.80):
    p1 = baseline_rate
    p2 = baseline_rate + minimum_detectable_effect
    z_alpha = stats.norm.ppf(1 - alpha / 2)
    z_beta = stats.norm.ppf(power)
    p_bar = (p1 + p2) / 2
    numerator = (z_alpha * math.sqrt(2 * p_bar * (1 - p_bar)) +
                 z_beta * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    denominator = (p2 - p1) ** 2
    return math.ceil(numerator / denominator)
