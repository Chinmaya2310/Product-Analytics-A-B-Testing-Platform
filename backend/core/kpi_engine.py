"""KPI Engine — computes business metrics from raw events."""
from datetime import datetime, timedelta
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import text


class KPIEngine:

    def get_all_kpis(self, db: Session) -> Dict[str, Any]:
        now = datetime.utcnow()
        dau = self._active_users(db, 1)
        mau = self._active_users(db, 30)
        return {
            "dau": dau, "wau": self._active_users(db, 7), "mau": mau,
            "stickiness": round(dau / mau * 100, 1) if mau else 0,
            "retention_rate_d7": self._retention_rate(db, 7),
            "retention_rate_d30": self._retention_rate(db, 30),
            "churn_rate": self._churn_rate(db),
            "conversion_rate": self._conversion_rate(db, 30),
            "revenue_per_user": self._revenue_per_user(db, 30),
            "total_revenue_30d": self._total_revenue(db, 30),
            "new_users_today": self._new_users(db, 1),
            "new_users_7d": self._new_users(db, 7),
            "generated_at": now.isoformat(),
        }

    def _active_users(self, db, days):
        try:
            row = db.execute(text("SELECT COUNT(DISTINCT user_id) FROM events WHERE timestamp >= :s"), {"s": datetime.utcnow() - timedelta(days=days)}).fetchone()
            return row[0] or 0
        except Exception:
            return 0

    def _new_users(self, db, days):
        try:
            row = db.execute(text("SELECT COUNT(*) FROM users WHERE created_at >= :s"), {"s": datetime.utcnow() - timedelta(days=days)}).fetchone()
            return row[0] or 0
        except Exception:
            return 0

    def _retention_rate(self, db, day):
        try:
            q = text("""
                WITH cohort AS (SELECT DISTINCT user_id FROM events WHERE DATE(timestamp) = CURRENT_DATE - :age),
                retained AS (SELECT DISTINCT e.user_id FROM events e JOIN cohort c ON e.user_id = c.user_id
                             WHERE DATE(timestamp) BETWEEN CURRENT_DATE - :ds AND CURRENT_DATE - :de)
                SELECT COUNT(DISTINCT cohort.user_id), COUNT(DISTINCT retained.user_id)
                FROM cohort LEFT JOIN retained ON cohort.user_id = retained.user_id
            """)
            row = db.execute(q, {"age": day + 1, "ds": day + 1, "de": max(day - 1, 0)}).fetchone()
            if row and row[0]:
                return round(row[1] / row[0] * 100, 1)
        except Exception:
            pass
        return 0.0

    def _churn_rate(self, db, inactive_days=30):
        mau = self._active_users(db, 30)
        if mau == 0:
            return 0.0
        try:
            q = text("""
                SELECT COUNT(DISTINCT user_id) FROM users
                WHERE id NOT IN (SELECT DISTINCT user_id FROM events WHERE timestamp >= :s)
                AND created_at < :c
            """)
            row = db.execute(q, {"s": datetime.utcnow() - timedelta(days=inactive_days), "c": datetime.utcnow() - timedelta(days=inactive_days)}).fetchone()
            churned = row[0] or 0
            return round(churned / (mau + churned) * 100, 1)
        except Exception:
            return 0.0

    def _conversion_rate(self, db, days):
        since = datetime.utcnow() - timedelta(days=days)
        try:
            visitors = db.execute(text("SELECT COUNT(DISTINCT user_id) FROM events WHERE timestamp >= :s"), {"s": since}).fetchone()[0] or 1
            converted = db.execute(text("SELECT COUNT(DISTINCT user_id) FROM events WHERE event_type='purchase' AND timestamp >= :s"), {"s": since}).fetchone()[0] or 0
            return round(converted / visitors * 100, 2)
        except Exception:
            return 0.0

    def _total_revenue(self, db, days):
        try:
            row = db.execute(text("SELECT COALESCE(SUM((properties->>'amount')::float),0) FROM events WHERE event_type='purchase' AND timestamp >= :s"), {"s": datetime.utcnow() - timedelta(days=days)}).fetchone()
            return round(row[0] or 0.0, 2)
        except Exception:
            return 0.0

    def _revenue_per_user(self, db, days):
        mau = self._active_users(db, days)
        if mau == 0:
            return 0.0
        return round(self._total_revenue(db, days) / mau, 2)

    def get_daily_active_trend(self, db, days=30) -> List[Dict]:
        try:
            rows = db.execute(text("SELECT DATE(timestamp) AS day, COUNT(DISTINCT user_id) AS dau FROM events WHERE timestamp >= :s GROUP BY day ORDER BY day"), {"s": datetime.utcnow() - timedelta(days=days)}).fetchall()
            return [{"date": str(r[0]), "dau": r[1]} for r in rows]
        except Exception:
            return []

    def get_event_breakdown(self, db, days=7) -> List[Dict]:
        try:
            rows = db.execute(text("SELECT event_type, COUNT(*) AS count FROM events WHERE timestamp >= :s GROUP BY event_type ORDER BY count DESC"), {"s": datetime.utcnow() - timedelta(days=days)}).fetchall()
            return [{"event_type": r[0], "count": r[1]} for r in rows]
        except Exception:
            return []
