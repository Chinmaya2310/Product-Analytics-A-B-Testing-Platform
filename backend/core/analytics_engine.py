"""Analytics Engine: Retention, Funnels, Cohorts."""
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import text


class AnalyticsEngine:

    def get_retention_matrix(self, db: Session, cohort_weeks: int = 8) -> Dict[str, Any]:
        try:
            query = text("""
                WITH first_seen AS (
                    SELECT user_id, DATE_TRUNC('week', MIN(timestamp)) AS cohort_week FROM events GROUP BY user_id
                ),
                user_activity AS (
                    SELECT e.user_id, DATE_TRUNC('week', e.timestamp) AS activity_week, f.cohort_week
                    FROM events e JOIN first_seen f ON e.user_id = f.user_id
                )
                SELECT cohort_week, activity_week, COUNT(DISTINCT user_id) AS users
                FROM user_activity
                WHERE cohort_week >= NOW() - INTERVAL '70 days'
                GROUP BY cohort_week, activity_week ORDER BY cohort_week, activity_week
            """)
            rows = db.execute(query).fetchall()
            if rows:
                df = pd.DataFrame(rows, columns=["cohort_week", "activity_week", "users"])
                df["week_number"] = ((df["activity_week"] - df["cohort_week"]).dt.days / 7).astype(int)
                matrix = {}
                cohort_sizes = df[df["week_number"] == 0].set_index("cohort_week")["users"]
                for cohort, group in df.groupby("cohort_week"):
                    size = cohort_sizes.get(cohort, 1)
                    matrix[str(cohort.date())] = {int(row["week_number"]): round(row["users"] / size * 100, 1) for _, row in group.iterrows()}
                return {"matrix": matrix, "cohort_weeks": cohort_weeks, "generated_at": datetime.utcnow().isoformat()}
        except Exception:
            pass
        return self._mock_retention_matrix(cohort_weeks)

    def _mock_retention_matrix(self, weeks: int) -> Dict[str, Any]:
        matrix = {}
        base = datetime.utcnow()
        for w in range(weeks):
            date = (base - timedelta(weeks=weeks - w)).strftime("%Y-%m-%d")
            decay = [100, 55, 42, 37, 33, 30, 28, 26]
            matrix[date] = {i: decay[i] if i < len(decay) and i <= w else None for i in range(weeks)}
        return {"matrix": matrix, "cohort_weeks": weeks, "mock": True}

    def get_funnel(self, db: Session, steps: List[str], lookback_days: int = 30) -> Dict[str, Any]:
        since = datetime.utcnow() - timedelta(days=lookback_days)
        results = []
        prev_users: Optional[set] = None
        for step in steps:
            try:
                q = text("SELECT DISTINCT user_id FROM events WHERE event_type = :etype AND timestamp >= :since")
                rows = db.execute(q, {"etype": step, "since": since}).fetchall()
                step_users = {r[0] for r in rows}
            except Exception:
                step_users = set()
            if prev_users is not None:
                step_users = step_users & prev_users
            results.append({"step": step, "users": len(step_users), "conversion_from_prev": None, "conversion_from_top": None})
            prev_users = step_users
        top = results[0]["users"] if results else 1
        for i, r in enumerate(results):
            r["conversion_from_top"] = round(r["users"] / top * 100, 1) if top else 0
            if i > 0:
                prev = results[i - 1]["users"]
                r["conversion_from_prev"] = round(r["users"] / prev * 100, 1) if prev else 0
            else:
                r["conversion_from_prev"] = 100.0
        return {"steps": results, "lookback_days": lookback_days, "generated_at": datetime.utcnow().isoformat()}

    def get_kpi_snapshot(self, db: Session) -> Dict[str, Any]:
        now = datetime.utcnow()
        def count_users(days):
            try:
                row = db.execute(text("SELECT COUNT(DISTINCT user_id) FROM events WHERE timestamp >= :s"), {"s": now - timedelta(days=days)}).fetchone()
                return row[0] or 0
            except Exception:
                return 0
        dau, wau, mau = count_users(1), count_users(7), count_users(30)
        return {"dau": dau, "wau": wau, "mau": mau, "stickiness": round(dau / mau * 100, 1) if mau else 0, "generated_at": now.isoformat()}

    def get_cohort_revenue(self, db: Session, cohorts: int = 6) -> list:
        try:
            q = text("""
                SELECT DATE_TRUNC('month', u.created_at) AS cohort_month,
                       SUM((e.properties->>'amount')::float) AS revenue,
                       COUNT(DISTINCT e.user_id) AS paying_users
                FROM events e JOIN users u ON e.user_id = u.id
                WHERE e.event_type = 'purchase' AND u.created_at >= NOW() - INTERVAL '180 days'
                GROUP BY cohort_month ORDER BY cohort_month
            """)
            rows = db.execute(q).fetchall()
            return [{"cohort": str(r[0].date()) if r[0] else "unknown", "revenue": round(r[1] or 0, 2), "paying_users": r[2], "arpu": round((r[1] or 0) / (r[2] or 1), 2)} for r in rows]
        except Exception:
            return []
