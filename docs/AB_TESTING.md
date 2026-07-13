# A/B Testing Guide

## Statistical Foundation

This platform uses **frequentist hypothesis testing** via the two-proportion z-test.

### Null Hypothesis
H₀: The conversion rates of control and treatment are equal.  
H₁: The conversion rates differ.

### Key Concepts

| Term | Definition |
|------|-----------|
| p-value | Probability of observing results this extreme if H₀ is true |
| α (alpha) | Significance level — threshold for rejecting H₀ (typically 0.05) |
| Power (1-β) | Probability of detecting a true effect (typically 0.80) |
| MDE | Minimum detectable effect — smallest lift you care about |
| Sample size | Visitors needed per variant before reading results |

---

## Experiment Lifecycle

```
DRAFT → RUNNING → COMPLETED
         ↓
       PAUSED → RUNNING
```

1. **Create** the experiment with variants, metric, and statistical parameters
2. **Calculate** required sample size automatically
3. **Start** the experiment (status → `running`)
4. **Assign** users to variants (deterministic hash-based)
5. **Track** conversion events
6. **Read** results only after required sample size is reached
7. **Stop** experiment when significance is achieved or sample size hit

---

## Variant Assignment

Assignment uses an MD5 hash of `experiment_id:user_id`, mapped to a [0, 1) bucket:

```python
hash_int = int(hashlib.md5(f"{exp_id}:{user_id}".encode()).hexdigest(), 16)
bucket = (hash_int % 10000) / 10000.0
```

This guarantees:
- **Determinism**: Same user always gets the same variant
- **No database lookup needed** for assignment
- **Uniform distribution** across variants

---

## Reading Results Correctly

### ✅ DO
- Wait for the required sample size before reading results
- Pre-register your hypothesis and primary metric
- Run the experiment for at least one full business cycle

### ❌ DON'T
- Stop early the moment p < 0.05 (peeking problem)
- Change the primary metric after starting
- Run multiple simultaneous experiments on overlapping user groups without accounting for interaction effects

---

## Interpreting the Output

```json
{
  "p_value": 0.012,
  "is_significant": true,
  "relative_lift": 0.25,
  "confidence_interval": [0.01, 0.05],
  "confidence_level": 95
}
```

- **p_value = 0.012**: If the null hypothesis were true, we'd see results this extreme only 1.2% of the time → reject H₀
- **relative_lift = 0.25**: Treatment converts 25% better than control
- **confidence_interval [0.01, 0.05]**: The true absolute difference in conversion rates is between +1% and +5% with 95% confidence

---

## Sample Size Formula

```
n = (z_α/2 × √(2p̄(1-p̄)) + z_β × √(p₁(1-p₁) + p₂(1-p₂)))² / (p₂ - p₁)²
```

Where p₁ = baseline rate, p₂ = baseline + MDE, p̄ = (p₁+p₂)/2

Example: baseline=10%, MDE=2%, α=0.05, power=0.80 → **n ≈ 3,842 per variant**
