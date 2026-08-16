"""
===========================================
 AROGYA AI — Seed Sample Data
===========================================
Run this script to populate the SQLite database
with synthetic/sample health data for demonstration.

This uses ONLY synthetic data — NOT real patient data.
"""

import os
import sys

# Ensure project root is importable
sys.path.insert(0, os.path.dirname(__file__))

from database.crud import (
    add_health_metrics,
    add_medication,
    add_health_goal,
    get_recent_health_metrics,
    get_all_medications,
    get_active_health_goals,
)


def seed_sample_data():
    """Insert synthetic health data for testing."""

    print("🏥 Seeding Arogya AI with sample data...\n")

    # ── Sample Health Metrics (7 days) ──
    sample_metrics = [
        {"metric_date": "2026-08-01", "steps": 6500,  "calories": 2100, "sleep_hours": 6.5, "heart_rate": 78, "weight": 72.0, "blood_pressure": "122/80", "water_intake": 2.0},
        {"metric_date": "2026-08-02", "steps": 8200,  "calories": 1950, "sleep_hours": 7.0, "heart_rate": 74, "weight": 71.8, "blood_pressure": "118/78", "water_intake": 2.5},
        {"metric_date": "2026-08-03", "steps": 4300,  "calories": 2400, "sleep_hours": 5.5, "heart_rate": 82, "weight": 72.1, "blood_pressure": "125/82", "water_intake": 1.5},
        {"metric_date": "2026-08-04", "steps": 10500, "calories": 2000, "sleep_hours": 8.0, "heart_rate": 70, "weight": 71.9, "blood_pressure": "116/76", "water_intake": 3.0},
        {"metric_date": "2026-08-05", "steps": 7800,  "calories": 2200, "sleep_hours": 7.5, "heart_rate": 72, "weight": 71.7, "blood_pressure": "120/80", "water_intake": 2.2},
        {"metric_date": "2026-08-06", "steps": 3200,  "calories": 2600, "sleep_hours": 4.0, "heart_rate": 88, "weight": 72.3, "blood_pressure": "130/85", "water_intake": 1.0},
        {"metric_date": "2026-08-07", "steps": 9100,  "calories": 1900, "sleep_hours": 7.0, "heart_rate": 73, "weight": 71.6, "blood_pressure": "118/78", "water_intake": 2.8},
    ]

    for m in sample_metrics:
        add_health_metrics(**m)
    print(f"  ✅ Added {len(sample_metrics)} days of health metrics")

    # ── Sample Medications ──
    sample_medications = [
        {"medicine_name": "Vitamin D3", "dosage": "1000 IU", "schedule": "Once daily", "reminder_time": "09:00", "notes": "With breakfast"},
        {"medicine_name": "Multivitamin", "dosage": "1 tablet", "schedule": "Once daily", "reminder_time": "09:00", "notes": "After breakfast"},
        {"medicine_name": "Omega-3", "dosage": "1000mg", "schedule": "Once daily", "reminder_time": "13:00", "notes": "After lunch"},
    ]

    for med in sample_medications:
        add_medication(**med)
    print(f"  ✅ Added {len(sample_medications)} medications")

    # ── Sample Health Goals ──
    sample_goals = [
        {"goal_type": "daily_steps", "target_value": "10000", "unit": "steps", "target_date": "2026-09-01", "notes": "Increase gradually"},
        {"goal_type": "sleep_hours", "target_value": "8", "unit": "hours", "target_date": "2026-09-01", "notes": "Improve sleep hygiene"},
        {"goal_type": "water_intake", "target_value": "3", "unit": "liters", "target_date": "2026-08-15", "notes": "Stay hydrated"},
    ]

    for goal in sample_goals:
        add_health_goal(**goal)
    print(f"  ✅ Added {len(sample_goals)} health goals")

    # ── Verify ──
    print("\n--- Verification ---")
    print(f"  Recent Metrics: {len(get_recent_health_metrics(7))} records")
    print(f"  Active Medications: {len(get_all_medications())} records")
    print(f"  Active Goals: {len(get_active_health_goals())} records")
    print("\n🏥 Sample data seeding complete!")


if __name__ == "__main__":
    seed_sample_data()
