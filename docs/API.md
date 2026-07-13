# API Documentation

Full interactive docs are always available at `http://localhost:8000/docs` (Swagger UI) and `http://localhost:8000/redoc`.

---

## Base URL

```
http://localhost:8000
```

---

## Authentication

Currently open — no authentication required for local/dev use. For production, add an API key or OAuth2 middleware.

---

## Event Tracking

### POST `/api/events/track`

Track a single user event.

**Request body:**
```json
{
  "user_id": "user_001",
  "event_type": "purchase",
  "properties": { "amount": 49.99, "currency": "USD" },
  "timestamp": "2024-03-15T14:30:00Z",
  "session_id": "sess_abc",
  "platform": "web"
}
```

**Supported event types:** `signup`, `login`, `page_view`, `add_to_cart`, `checkout_start`, `purchase`, `feature_used`, `session_start`, `session_end`

**Response:**
```json
{ "event_id": "uuid", "status": "tracked" }
```

---

### POST `/api/events/batch`

Track multiple events in one call (max 1000 per request recommended).

```json
{
  "events": [
    { "user_id": "u1", "event_type": "login", "properties": {} },
    { "user_id": "u2", "event_type": "purchase", "properties": { "amount": 29 } }
  ]
}
```

---

### GET `/api/events/user/{user_id}`

Get recent events for a user.

Query params: `limit` (default 50), `event_type` (filter)

---

## Analytics

### GET `/api/analytics/kpis`

Returns a full KPI snapshot:

```json
{
  "dau": 1243,
  "wau": 8712,
  "mau": 31540,
  "stickiness": 3.9,
  "conversion_rate": 4.7,
  "churn_rate": 6.2,
  "revenue_per_user": 14.85,
  "total_revenue_30d": 468249.0,
  "new_users_today": 87,
  "generated_at": "2024-03-15T00:00:00"
}
```

---

### GET `/api/analytics/retention`

Cohort retention matrix. Query: `cohort_weeks` (default 8).

```json
{
  "matrix": {
    "2024-01-01": { "0": 100, "1": 55, "2": 42 },
    "2024-01-08": { "0": 100, "1": 58 }
  }
}
```

---

### GET `/api/analytics/funnel`

Funnel conversion analysis.

Query: `steps` (repeated param), `lookback_days`

Example: `?steps=signup&steps=login&steps=purchase&lookback_days=30`

---

## A/B Testing

### POST `/api/experiments/create`

```json
{
  "name": "Checkout Flow Test",
  "variants": [
    { "name": "control", "weight": 0.5 },
    { "name": "new_flow", "weight": 0.5 }
  ],
  "primary_metric": "purchase",
  "baseline_rate": 0.12,
  "minimum_detectable_effect": 0.02,
  "significance_level": 0.05,
  "power": 0.80
}
```

Returns: `{ "experiment_id": "...", "required_sample_size_per_variant": 3842 }`

---

### POST `/api/experiments/{id}/start` / `/stop`

Transition experiment between `draft → running → completed`.

---

### POST `/api/experiments/{id}/assign`

```json
{ "user_id": "user_123" }
```

Returns: `{ "variant": "new_flow", "is_new": true }`

Assignment is **deterministic** — same user always gets same variant.

---

### POST `/api/experiments/{id}/convert`

```json
{ "user_id": "user_123", "value": 49.99 }
```

---

### GET `/api/experiments/{id}/results`

```json
{
  "variant_stats": {
    "control": { "visitors": 1500, "conversions": 180, "conversion_rate": 0.12 },
    "new_flow": { "visitors": 1500, "conversions": 225, "conversion_rate": 0.15 }
  },
  "significance_test": {
    "p_value": 0.012,
    "is_significant": true,
    "relative_lift": 0.25,
    "confidence_interval": [0.01, 0.05],
    "confidence_level": 95
  }
}
```

---

### GET `/api/experiments/tools/sample-size`

Query: `baseline_rate`, `mde`, `alpha` (default 0.05), `power` (default 0.80)

```json
{
  "sample_size_per_variant": 3842,
  "total_sample_size": 7684,
  "baseline_rate": 0.12,
  "minimum_detectable_effect": 0.02
}
```

---

## Machine Learning

### POST `/api/ml/churn/predict`

```json
{
  "days_since_last_event": 45,
  "event_count_30d": 3,
  "purchase_count_90d": 0,
  "session_count_7d": 1,
  "avg_daily_events": 0.2,
  "model": "xgboost"
}
```

Returns: `{ "churn_probability": 0.82, "risk_level": "high" }`

Models: `xgboost`, `random_forest`, `logistic_regression`

---

### POST `/api/ml/segment`

```json
{
  "users": [
    { "user_id": "u1", "recency_days": 2, "frequency": 50, "monetary": 500 }
  ]
}
```

Returns: `{ "segmented_users": [{ ..., "segment_name": "Power Users" }] }`
