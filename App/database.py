"""
===========================================
 AROGYA AI — SQLite Database Service
===========================================
Handles all user health-tracking data:
  • medication schedules
  • health metrics history
  • health goals

Chroma handles the RAG knowledge base separately.
SQLite handles user-specific monitoring / tracking data.
"""

import sqlite3
import os
import json
from datetime import datetime


DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "arogya.db")


def _get_connection() -> sqlite3.Connection:
    """Return a connection to the Arogya AI SQLite database."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database() -> None:
    """Create tables if they do not already exist."""
    conn = _get_connection()
    cursor = conn.cursor()

    # ── Medication Tracking ──
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            medicine_name TEXT NOT NULL,
            dosage TEXT,
            schedule TEXT,
            reminder_time TEXT,
            start_date TEXT,
            end_date TEXT,
            notes TEXT,
            adherence_status TEXT DEFAULT 'active',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ── Health Metrics ──
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS health_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            metric_date TEXT NOT NULL,
            steps INTEGER,
            calories INTEGER,
            sleep_hours REAL,
            heart_rate INTEGER,
            weight REAL,
            blood_pressure TEXT,
            water_intake REAL,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ── Health Goals ──
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS health_goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            goal_type TEXT NOT NULL,
            target_value TEXT,
            current_value TEXT,
            unit TEXT,
            status TEXT DEFAULT 'active',
            start_date TEXT,
            target_date TEXT,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
#  Medication CRUD
# ─────────────────────────────────────────────

def add_medication(medicine_name: str, dosage: str = "", schedule: str = "",
                   reminder_time: str = "", notes: str = "") -> dict:
    """Insert a new medication record and return confirmation."""
    conn = _get_connection()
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
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM medications WHERE adherence_status = 'active' ORDER BY created_at DESC")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def update_medication_adherence(med_id: int, status: str) -> dict:
    """Update the adherence status of a medication (e.g. 'taken', 'missed', 'stopped')."""
    conn = _get_connection()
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
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM medications WHERE id = ?", (med_id,))
    conn.commit()
    conn.close()
    return {"id": med_id, "status": "deleted"}


# ─────────────────────────────────────────────
#  Health Metrics CRUD
# ─────────────────────────────────────────────

def add_health_metrics(metric_date: str, steps: int = 0, calories: int = 0,
                       sleep_hours: float = 0.0, heart_rate: int = 0,
                       weight: float = 0.0, blood_pressure: str = "",
                       water_intake: float = 0.0, notes: str = "") -> dict:
    """Insert a daily health metrics record."""
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO health_metrics
           (metric_date, steps, calories, sleep_hours, heart_rate, weight, blood_pressure, water_intake, notes)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (metric_date, steps, calories, sleep_hours, heart_rate, weight, blood_pressure, water_intake, notes)
    )
    conn.commit()
    conn.close()
    return {"metric_date": metric_date, "status": "recorded"}


def get_recent_health_metrics(limit: int = 7) -> list[dict]:
    """Return the most recent N health metric records."""
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM health_metrics ORDER BY metric_date DESC LIMIT ?", (limit,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def delete_all_health_data() -> dict:
    """Delete all health metrics and medication data. Provides data deletion capability."""
    conn = _get_connection()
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
    conn = _get_connection()
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    cursor.execute(
        """INSERT INTO health_goals
           (goal_type, target_value, unit, start_date, target_date, notes, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (goal_type, target_value, unit, now, target_date, notes, now, now)
    )
    conn.commit()
    conn.close()
    return {"goal_type": goal_type, "status": "created"}


def get_active_health_goals() -> list[dict]:
    """Return all active health goals."""
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM health_goals WHERE status = 'active' ORDER BY created_at DESC")
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


# ─────────────────────────────────────────────
#  Initialization on import
# ─────────────────────────────────────────────
initialize_database()


if __name__ == "__main__":
    print("Database initialized successfully at:", os.path.abspath(DB_PATH))
    # Quick smoke test
    add_health_metrics("2026-08-08", steps=8000, calories=2100, sleep_hours=7.5, heart_rate=72)
    add_medication("Paracetamol", dosage="500mg", schedule="Twice daily", reminder_time="08:00, 20:00")
    add_health_goal("daily_steps", "10000", unit="steps", target_date="2026-09-01")
    print("Sample data inserted.")
    print("Recent metrics:", get_recent_health_metrics(3))
    print("Active medications:", get_all_medications())
    print("Active goals:", get_active_health_goals())
