"""
===========================================
 AROGYA AI — Healthcare Tools
===========================================
Standalone healthcare tool functions decorated
with @tool, used by both agents.

Tools:
  1. health_information_tool    — RAG-based medical info retrieval
  2. medication_information_tool — medication lookup via RAG
  3. health_metrics_tool         — process & summarize health metrics from SQLite
  4. health_risk_tool            — basic rule-based health-risk assessment
  5. medication_tracker_tool     — add/view medication schedules in SQLite
  6. fitness_summary_tool        — summarize fitness / activity data
"""

import os
import sys
import json

# ── Ensure project root is on sys.path (works for direct execution & package import) ──
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from langchain_core.tools import tool
from dotenv import load_dotenv

load_dotenv()

# ── Lazy imports to avoid circular-import issues ──
_rag_service_instance = None


def _get_rag_service():
    global _rag_service_instance
    if _rag_service_instance is None:
        from App.rag_service import RAGService
        _rag_service_instance = RAGService()
    return _rag_service_instance


def _get_db():
    from App import database as db
    return db


# ─────────────────────────────────────────────
#  Tool 1 — Health Information (RAG)
# ─────────────────────────────────────────────

@tool
def health_information_tool(query: str) -> str:
    """
    Retrieves reliable medical / health information from the Arogya AI
    healthcare knowledge base using RAG.

    Arguments:
        query -> A specific medical or health question
                 (e.g. "What are common causes of persistent headaches?")
    """
    rag_service = _get_rag_service()
    retriever = rag_service.get_retriever()
    docs = retriever.invoke(query)
    if not docs:
        return ("No relevant information found in the healthcare knowledge base. "
                "Please consult a medical professional for accurate guidance.")
    result_parts = []
    for i, doc in enumerate(docs, 1):
        source = doc.metadata.get("source", "Healthcare Knowledge Base")
        result_parts.append(f"[Source {i}: {os.path.basename(source)}]\n{doc.page_content}")
    return "\n\n".join(result_parts)


# ─────────────────────────────────────────────
#  Tool 2 — Medication Information (RAG)
# ─────────────────────────────────────────────

@tool
def medication_information_tool(query: str) -> str:
    """
    Retrieves medication-related information from the healthcare knowledge base.

    Arguments:
        query -> A specific question about a medication
                 (e.g. "What are the side effects of Metformin?")
    """
    rag_service = _get_rag_service()
    retriever = rag_service.get_retriever()
    docs = retriever.invoke(query)
    if not docs:
        return ("No medication information found in the knowledge base. "
                "Please consult a pharmacist or physician for medication guidance.")
    result_parts = []
    for i, doc in enumerate(docs, 1):
        source = doc.metadata.get("source", "Healthcare Knowledge Base")
        result_parts.append(f"[Medication Source {i}: {os.path.basename(source)}]\n{doc.page_content}")
    return "\n\n".join(result_parts)


# ─────────────────────────────────────────────
#  Tool 3 — Health Metrics (SQLite)
# ─────────────────────────────────────────────

@tool
def health_metrics_tool(action: str, data: str = "{}") -> str:
    """
    Processes health metrics. Supports two actions:

    action = "record"  →  Records health metrics supplied as JSON in `data`.
        Example data: {"metric_date":"2026-08-08","steps":8000,"calories":2100,
                       "sleep_hours":7,"heart_rate":72}

    action = "summary" →  Returns a summary of the most recent health metrics.
        The `data` field can optionally contain {"limit": 7} to control how many days.

    Arguments:
        action -> "record" or "summary"
        data   -> JSON string with relevant fields
    """
    db = _get_db()
    parsed = json.loads(data) if data else {}

    if action == "record":
        result = db.add_health_metrics(
            metric_date=parsed.get("metric_date", ""),
            steps=parsed.get("steps", 0),
            calories=parsed.get("calories", 0),
            sleep_hours=parsed.get("sleep_hours", 0.0),
            heart_rate=parsed.get("heart_rate", 0),
            weight=parsed.get("weight", 0.0),
            blood_pressure=parsed.get("blood_pressure", ""),
            water_intake=parsed.get("water_intake", 0.0),
            notes=parsed.get("notes", "")
        )
        return json.dumps(result)

    elif action == "summary":
        limit = parsed.get("limit", 7)
        metrics = db.get_recent_health_metrics(limit)
        if not metrics:
            return "No health metrics recorded yet."

        # Build a human-readable summary
        summary_lines = [f"[METRICS] Health Metrics Summary (Last {len(metrics)} records):\n"]
        total_steps, total_cal, total_sleep, hr_vals = 0, 0, 0.0, []
        for m in metrics:
            summary_lines.append(
                f"  Date: {m['metric_date']} | Steps: {m['steps']} | "
                f"Calories: {m['calories']} | Sleep: {m['sleep_hours']}h | "
                f"HR: {m['heart_rate']} bpm"
            )
            total_steps += (m["steps"] or 0)
            total_cal += (m["calories"] or 0)
            total_sleep += (m["sleep_hours"] or 0)
            if m["heart_rate"]:
                hr_vals.append(m["heart_rate"])

        n = len(metrics)
        avg_hr = round(sum(hr_vals) / len(hr_vals), 1) if hr_vals else "N/A"
        summary_lines.append(f"\n  Averages -> Steps: {total_steps // n}, "
                             f"Calories: {total_cal // n}, "
                             f"Sleep: {round(total_sleep / n, 1)}h, "
                             f"Heart Rate: {avg_hr} bpm")
        return "\n".join(summary_lines)

    return "Invalid action. Use 'record' or 'summary'."


# ─────────────────────────────────────────────
#  Tool 4 — Health Risk Assessment (Rule-Based)
# ─────────────────────────────────────────────

@tool
def health_risk_tool(data: str) -> str:
    """
    Performs a BASIC rule-based health-risk assessment using
    supplied health data.  This is NOT a medical diagnosis.

    Arguments:
        data -> JSON string of health data, e.g.
                {"heart_rate": 95, "sleep_hours": 4, "steps": 2000,
                 "blood_pressure": "150/95", "bmi": 31}
    """
    parsed = json.loads(data) if data else {}
    flags = []
    recommendations = []

    # Heart rate
    hr = parsed.get("heart_rate", 0)
    if hr:
        if hr > 100:
            flags.append(f"[!] Elevated resting heart rate ({hr} bpm). Normal range: 60-100 bpm.")
            recommendations.append("Monitor heart rate regularly; consult a healthcare provider if persistently high.")
        elif hr < 50:
            flags.append(f"[!] Low resting heart rate ({hr} bpm).")
            recommendations.append("A very low heart rate may need medical evaluation unless you are a trained athlete.")

    # Sleep
    sleep = parsed.get("sleep_hours", 0)
    if sleep:
        if sleep < 5:
            flags.append(f"[!] Insufficient sleep ({sleep}h). Recommended: 7-9 hours for adults.")
            recommendations.append("Prioritize sleep hygiene; persistent sleep deprivation increases health risks.")
        elif sleep > 10:
            flags.append(f"[i] Excessive sleep ({sleep}h). This may indicate underlying fatigue or health issues.")

    # Steps / Activity
    steps = parsed.get("steps", 0)
    if steps and steps < 3000:
        flags.append(f"[!] Very low daily activity ({steps} steps). Recommended: 7,000-10,000 steps.")
        recommendations.append("Gradually increase daily walking; even small increases are beneficial.")

    # Blood pressure (simple parse)
    bp = parsed.get("blood_pressure", "")
    if bp and "/" in bp:
        try:
            systolic, diastolic = map(int, bp.split("/"))
            if systolic >= 140 or diastolic >= 90:
                flags.append(f"[!] Elevated blood pressure ({bp}). Stage 2 hypertension threshold: 140/90.")
                recommendations.append("Regular blood pressure monitoring and medical consultation are advised.")
            elif systolic >= 130 or diastolic >= 80:
                flags.append(f"[i] Elevated blood pressure ({bp}). Pre-hypertension range.")
        except ValueError:
            pass

    # BMI
    bmi = parsed.get("bmi", 0)
    if bmi:
        if bmi >= 30:
            flags.append(f"[!] BMI of {bmi} falls in the obese range (>=30).")
            recommendations.append("Consult a healthcare provider for a comprehensive wellness plan.")
        elif bmi >= 25:
            flags.append(f"[i] BMI of {bmi} falls in the overweight range (25-29.9).")
        elif bmi < 18.5:
            flags.append(f"[!] BMI of {bmi} is below normal range (<18.5).")

    if not flags:
        return ("[PASS] Basic health risk assessment: No immediate risk flags based on the supplied data.\n"
                "Note: This is a basic rule-based assessment, not a medical diagnosis.")

    result = "[HEALTH] BASIC HEALTH RISK ASSESSMENT\n"
    result += "(This is NOT a medical diagnosis. Consult a healthcare professional for clinical evaluation.)\n\n"
    result += "Risk Flags:\n" + "\n".join(flags)
    if recommendations:
        result += "\n\nRecommendations:\n" + "\n".join(f"  - {r}" for r in recommendations)
    result += ("\n\nDisclaimer: This information is for educational and health-monitoring "
               "purposes only and is not a substitute for professional medical advice.")
    return result


# ─────────────────────────────────────────────
#  Tool 5 — Medication Tracker (SQLite)
# ─────────────────────────────────────────────

@tool
def medication_tracker_tool(action: str, data: str = "{}") -> str:
    """
    Manages medication schedules in the Arogya AI database.

    action = "add"     →  Adds a new medication.
        data example: {"medicine_name":"Paracetamol","dosage":"500mg",
                       "schedule":"Twice daily","reminder_time":"08:00, 20:00"}

    action = "list"    →  Lists all active medications.

    action = "update"  →  Updates adherence status.
        data example: {"id": 1, "status": "taken"}

    action = "delete"  →  Deletes a medication record.
        data example: {"id": 1}

    Arguments:
        action -> "add", "list", "update", or "delete"
        data   -> JSON string with relevant fields
    """
    db = _get_db()
    parsed = json.loads(data) if data else {}

    if action == "add":
        result = db.add_medication(
            medicine_name=parsed.get("medicine_name", "Unknown"),
            dosage=parsed.get("dosage", ""),
            schedule=parsed.get("schedule", ""),
            reminder_time=parsed.get("reminder_time", ""),
            notes=parsed.get("notes", "")
        )
        return f"[MED] Medication added: {json.dumps(result)}"

    elif action == "list":
        meds = db.get_all_medications()
        if not meds:
            return "No active medications found."
        lines = ["[MED] Active Medications:\n"]
        for m in meds:
            lines.append(
                f"  ID: {m['id']} | {m['medicine_name']} | "
                f"Dosage: {m['dosage']} | Schedule: {m['schedule']} | "
                f"Reminder: {m['reminder_time']}"
            )
        return "\n".join(lines)

    elif action == "update":
        result = db.update_medication_adherence(
            med_id=parsed.get("id", 0),
            status=parsed.get("status", "taken")
        )
        return f"[MED] Medication adherence updated: {json.dumps(result)}"

    elif action == "delete":
        result = db.delete_medication(med_id=parsed.get("id", 0))
        return f"[MED] Medication deleted: {json.dumps(result)}"

    return "Invalid action. Use 'add', 'list', 'update', or 'delete'."


# ─────────────────────────────────────────────
#  Tool 6 — Fitness Summary
# ─────────────────────────────────────────────

@tool
def fitness_summary_tool(days: int = 7) -> str:
    """
    Generates a fitness / activity summary from the last N days
    of health metrics stored in the database.

    Arguments:
        days -> Number of recent days to include (default 7)
    """
    db = _get_db()
    metrics = db.get_recent_health_metrics(days)
    if not metrics:
        return "No fitness data available. Please record health metrics first."

    total_steps = sum(m["steps"] or 0 for m in metrics)
    total_cal = sum(m["calories"] or 0 for m in metrics)
    total_sleep = sum(m["sleep_hours"] or 0 for m in metrics)
    n = len(metrics)

    summary = f"[FITNESS] Fitness Summary (Last {n} day(s)):\n"
    summary += f"  Total Steps:      {total_steps:,}\n"
    summary += f"  Avg Steps/Day:    {total_steps // n:,}\n"
    summary += f"  Total Calories:   {total_cal:,}\n"
    summary += f"  Avg Calories/Day: {total_cal // n:,}\n"
    summary += f"  Avg Sleep:        {round(total_sleep / n, 1)}h/night\n"

    # Simple activity level classification
    avg_steps = total_steps // n
    if avg_steps >= 10000:
        level = "Active"
    elif avg_steps >= 7000:
        level = "Moderately Active"
    elif avg_steps >= 4000:
        level = "Lightly Active"
    else:
        level = "Sedentary"
    summary += f"  Activity Level:   {level}\n"

    return summary


# ─────────────────────────────────────────────
#  Convenience: all tools list
# ─────────────────────────────────────────────

ALL_HEALTHCARE_TOOLS = [
    health_information_tool,
    medication_information_tool,
    health_metrics_tool,
    health_risk_tool,
    medication_tracker_tool,
    fitness_summary_tool,
]
