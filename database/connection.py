"""
===========================================
 AROGYA AI — Database Connection
===========================================
SQLite connection management and schema initialization.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "arogya.db")


def get_connection() -> sqlite3.Connection:
    """Return a connection to the Arogya AI SQLite database."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database() -> None:
    """Create tables if they do not already exist."""
    conn = get_connection()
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


# Initialize on import
initialize_database()
