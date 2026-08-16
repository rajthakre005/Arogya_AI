"""
===========================================
 AROGYA AI — Database CRUD Operations
===========================================
All Create, Read, Update, Delete operations
for medications, health metrics, and health goals.
"""

import json
from datetime import datetime
from database.connection import get_connection


# ─────────────────────────────────────────────
#  Medication CRUD
# ─────────────────────────────────────────────

def add_medication(medicine_name: str, dosage: str = "", schedule: str = "",
                   reminder_time: str = "", notes: str = "") -> dict:
    """Insert a new medication record and return confirmation."""
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    cursor.execute(
        """INSERT INTO medications
           (medicine_name, dosage, schedule, reminder_time, start_date, notes, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (medicine_name, dosage, schedule, reminder_time, now, notes, now, now)
    )
    conn.commit()
    med_id = cursor.lastrowid
    conn.close()
    return {"id": med_id, "medicine_name": medicine_name, "status": "added"}


def get_all_medications() -> list[dict]:
    """Return all active medications."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM medications WHERE adherence_status = 'active' ORDER BY created_at DESC")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def update_medication_adherence(med_id: int, status: str) -> dict:
    """Update the adherence status of a medication (e.g. 'taken', 'missed', 'stopped')."""
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    cursor.execute(
        "UPDATE medications SET adherence_status = ?, updated_at = ? WHERE id = ?",
        (status, now, med_id)
    )
    conn.commit()
    conn.close()
    return {"id": med_id, "adherence_status": status}


def delete_medication(med_id: int) -> dict:
    """Delete a medication record by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM medications WHERE id = ?", (med_id,))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return {"id": med_id, "status": "deleted", "affected": affected}


# ─────────────────────────────────────────────
#  Health Metrics CRUD
# ─────────────────────────────────────────────

def add_health_metrics(metric_date: str, steps: int = 0, calories: int = 0,
                       sleep_hours: float = 0.0, heart_rate: int = 0,
                       weight: float = 0.0, blood_pressure: str = "",
                       water_intake: float = 0.0, notes: str = "") -> dict:
    """Insert a daily health metrics record."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO health_metrics
           (metric_date, steps, calories, sleep_hours, heart_rate, weight, blood_pressure, water_intake, notes)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (metric_date, steps, calories, sleep_hours, heart_rate, weight, blood_pressure, water_intake, notes)
    )
    conn.commit()
    metric_id = cursor.lastrowid
    conn.close()
    return {"id": metric_id, "metric_date": metric_date, "status": "recorded"}


def get_recent_health_metrics(limit: int = 7) -> list[dict]:
    """Return the most recent N health metric records."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM health_metrics ORDER BY metric_date DESC LIMIT ?", (limit,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def delete_health_metric(metric_id: int) -> dict:
    """Delete a single health metric record by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM health_metrics WHERE id = ?", (metric_id,))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return {"id": metric_id, "status": "deleted", "affected": affected}


def delete_all_health_data() -> dict:
    """Delete all health metrics and medication data. Supports data deletion capability."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM health_metrics")
    cursor.execute("DELETE FROM medications")
    cursor.execute("DELETE FROM health_goals")
    conn.commit()
    conn.close()
    return {"status": "all_health_data_deleted"}


# ─────────────────────────────────────────────
#  Health Goals CRUD
# ─────────────────────────────────────────────

def add_health_goal(goal_type: str, target_value: str, unit: str = "",
                    target_date: str = "", notes: str = "") -> dict:
    """Add a new health goal."""
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    cursor.execute(
        """INSERT INTO health_goals
           (goal_type, target_value, unit, start_date, target_date, notes, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (goal_type, target_value, unit, now, target_date, notes, now, now)
    )
    conn.commit()
    goal_id = cursor.lastrowid
    conn.close()
    return {"id": goal_id, "goal_type": goal_type, "status": "created"}


def get_active_health_goals() -> list[dict]:
    """Return all active health goals."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM health_goals WHERE status = 'active' ORDER BY created_at DESC")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def delete_health_goal(goal_id: int) -> dict:
    """Delete a single health goal by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM health_goals WHERE id = ?", (goal_id,))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return {"id": goal_id, "status": "deleted", "affected": affected}
