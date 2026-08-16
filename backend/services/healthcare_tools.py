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
import json
from langchain_core.tools import tool

# ── Lazy imports to avoid circular-import issues ──
_rag_service_instance = None


def _get_rag_service():
    global _rag_service_instance
    if _rag_service_instance is None:
        try:
            from backend.services.rag_service import RAGService
            _rag_service_instance = RAGService()
        except Exception as e:
            print(f"[RAGService] Failed to initialize: {e}")
            return None
    return _rag_service_instance


def _get_db():
    from database import crud as db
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
    try:
        rag_service = _get_rag_service()
        if rag_service is None:
            return ("Healthcare knowledge base is not available (embedding service not configured). "
                    "Please consult a medical professional for accurate guidance.")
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
    except Exception as e:
        print(f"[health_information_tool] Error: {e}")
        return (f"Unable to query the healthcare knowledge base at this time ({type(e).__name__}). "
                "Please consult a medical professional for accurate guidance.")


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
    try:
        rag_service = _get_rag_service()
        if rag_service is None:
            return ("Medication knowledge base is not available (embedding service not configured). "
                    "Please consult a pharmacist or physician for medication guidance.")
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
    except Exception as e:
        print(f"[medication_information_tool] Error: {e}")
        return (f"Unable to query the medication knowledge base at this time ({type(e).__name__}). "
                "Please consult a pharmacist or physician for medication guidance.")


# ─────────────────────────────────────────────
#  Tool 3 — Health Metrics (SQLite)
# ─────────────────────────────────────────────

@tool
def health_metrics_tool(
    action: str,
    metric_date: str = "",
    steps: int = 0,
    calories: int = 0,
    sleep_hours: float = 0.0,
    heart_rate: int = 0,
    weight: float = 0.0,
    blood_pressure: str = "",
    water_intake: float = 0.0,
    notes: str = "",
    limit: int = 7,
) -> str:
    """
    Processes health metrics. Supports two actions:

    action = "record"  →  Records the supplied health metric values.
    action = "summary" →  Returns a summary of the most recent health metrics.

    Arguments:
        action         -> "record" or "summary"
        metric_date    -> Date of the metric (YYYY-MM-DD), used with "record"
        steps          -> Number of steps taken, used with "record"
        calories       -> Calories consumed or burned, used with "record"
        sleep_hours    -> Hours of sleep, used with "record"
        heart_rate     -> Resting heart rate in bpm, used with "record"
        weight         -> Body weight in kg, used with "record"
        blood_pressure -> Blood pressure reading e.g. "120/80", used with "record"
        water_intake   -> Water intake in liters, used with "record"
        notes          -> Additional notes, used with "record"
        limit          -> Number of recent days to retrieve, used with "summary" (default 7)
    """
    db = _get_db()

    if action == "record":
        result = db.add_health_metrics(
            metric_date=metric_date,
            steps=steps,
            calories=calories,
            sleep_hours=sleep_hours,
            heart_rate=heart_rate,
            weight=weight,
            blood_pressure=blood_pressure,
            water_intake=water_intake,
            notes=notes,
        )
        return json.dumps(result)

    elif action == "summary":
        metrics = db.get_recent_health_metrics(limit)
        if not metrics:
            return "No health metrics recorded yet."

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
def health_risk_tool(
    heart_rate: int = 0,
    sleep_hours: float = 0.0,
    steps: int = 0,
    blood_pressure: str = "",
    bmi: float = 0.0,
) -> str:
    """
    Performs a BASIC rule-based health-risk assessment using
    supplied health data.  This is NOT a medical diagnosis.

    Arguments:
        heart_rate     -> Resting heart rate in bpm (e.g. 95)
        sleep_hours    -> Hours of sleep per night (e.g. 4)
        steps          -> Daily step count (e.g. 2000)
        blood_pressure -> Blood pressure reading as "systolic/diastolic" (e.g. "150/95")
        bmi            -> Body Mass Index (e.g. 31)
    """
    flags = []
    recommendations = []

    hr = heart_rate
    if hr:
        if hr > 100:
            flags.append(f"[!] Elevated resting heart rate ({hr} bpm). Normal range: 60-100 bpm.")
            recommendations.append("Monitor heart rate regularly; consult a healthcare provider if persistently high.")
        elif hr < 50:
            flags.append(f"[!] Low resting heart rate ({hr} bpm).")
            recommendations.append("A very low heart rate may need medical evaluation unless you are a trained athlete.")

    if sleep_hours:
        if sleep_hours < 5:
            flags.append(f"[!] Insufficient sleep ({sleep_hours}h). Recommended: 7-9 hours for adults.")
            recommendations.append("Prioritize sleep hygiene; persistent sleep deprivation increases health risks.")
        elif sleep_hours > 10:
            flags.append(f"[i] Excessive sleep ({sleep_hours}h). This may indicate underlying fatigue or health issues.")

    if steps and steps < 3000:
        flags.append(f"[!] Very low daily activity ({steps} steps). Recommended: 7,000-10,000 steps.")
        recommendations.append("Gradually increase daily walking; even small increases are beneficial.")

    bp = blood_pressure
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
def medication_tracker_tool(
    action: str,
    medicine_name: str = "",
    dosage: str = "",
    schedule: str = "",
    reminder_time: str = "",
    notes: str = "",
    medication_id: int = 0,
    status: str = "taken",
) -> str:
    """
    Manages medication schedules in the Arogya AI database.

    action = "add"     →  Adds a new medication.
    action = "list"    →  Lists all active medications.
    action = "update"  →  Updates adherence status.
    action = "delete"  →  Deletes a medication record.

    Arguments:
        action          -> "add", "list", "update", or "delete"
        medicine_name   -> Name of the medication (used with "add")
        dosage          -> Dosage amount e.g. "500mg" (used with "add")
        schedule        -> Schedule e.g. "twice daily" (used with "add")
        reminder_time   -> Reminder time e.g. "08:00" (used with "add")
        notes           -> Additional notes (used with "add")
        medication_id   -> ID of the medication (used with "update" and "delete")
        status          -> Adherence status e.g. "taken" or "missed" (used with "update")
    """
    db = _get_db()

    if action == "add":
        result = db.add_medication(
            medicine_name=medicine_name or "Unknown",
            dosage=dosage,
            schedule=schedule,
            reminder_time=reminder_time,
            notes=notes,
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
            med_id=medication_id,
            status=status,
        )
        return f"[MED] Medication adherence updated: {json.dumps(result)}"

    elif action == "delete":
        result = db.delete_medication(med_id=medication_id)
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
