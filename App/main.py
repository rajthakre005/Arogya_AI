"""
===========================================
 AROGYA AI — FastAPI Backend
===========================================
Replaces: main.py (friend's Job Finding API)
Architecture: IDENTICAL to the friend's FastAPI setup

Endpoints:
  GET  /                  → API status
  GET  /health            → Health check
  POST /execute-workflow  → Run the Arogya AI workflow
  POST /add-medication    → Add medication to tracker
  GET  /medications       → List active medications
  POST /record-metrics    → Record daily health metrics
  GET  /metrics-summary   → Get health metrics summary
  POST /add-health-goal   → Add a health goal
  GET  /health-goals      → Get active health goals
  DELETE /delete-health-data → Delete all user health data (privacy)
"""

import os
import sys

# ── Ensure project root is on sys.path (works for direct execution & uvicorn) ──
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import json

app = FastAPI(
    title="Arogya AI API",
    version="1.0.0",
    description="Arogya AI — AI-Powered Healthcare Monitoring Assistant API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ── Pydantic Models ──

class HealthQuery(BaseModel):
    query: str

class MedicationInput(BaseModel):
    medicine_name: str
    dosage: str = ""
    schedule: str = ""
    reminder_time: str = ""
    notes: str = ""

class HealthMetricsInput(BaseModel):
    metric_date: str
    steps: int = 0
    calories: int = 0
    sleep_hours: float = 0.0
    heart_rate: int = 0
    weight: float = 0.0
    blood_pressure: str = ""
    water_intake: float = 0.0
    notes: str = ""

class HealthGoalInput(BaseModel):
    goal_type: str
    target_value: str
    unit: str = ""
    target_date: str = ""
    notes: str = ""


# ── Root & Health Check — mirrors friend's pattern ──

@app.get("/")
def root() -> dict:
    return {"message": "Arogya AI API is Live..."}


@app.get("/health")
def health_check() -> dict:
    return {"status": "OK"}


# ── Workflow Endpoint — mirrors /execute-workflow ──

from App.workflow import ExecuteWorkflow

@app.post("/execute-workflow")
def process_workflow(request: HealthQuery):
    """Execute the complete Arogya AI multi-agent workflow."""
    agent = ExecuteWorkflow()
    result = agent.run_workflow(user_query=request.query)
    return {"response": result["messages"][-1].content}


from starlette.responses import StreamingResponse
import asyncio

@app.post("/execute-workflow-stream")
async def process_workflow_stream(request: HealthQuery):
    """Execute the workflow with Server-Sent Events for live updates."""
    async def event_generator():
        yield f"data: {json.dumps({'type': 'status', 'message': 'Starting health assessment...'})}\n\n"
        await asyncio.sleep(0.1)
        yield f"data: {json.dumps({'type': 'status', 'message': 'Health Assessment Agent analyzing query...'})}\n\n"
        
        try:
            agent = ExecuteWorkflow()
            result = agent.run_workflow(user_query=request.query)
            response_text = result["messages"][-1].content
            yield f"data: {json.dumps({'type': 'status', 'message': 'Health Monitoring Agent completing report...'})}\n\n"
            yield f"data: {json.dumps({'type': 'result', 'response': response_text})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
        
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


# ── Medication Management Endpoints ──

from App import database as db

@app.post("/add-medication")
def add_medication(med: MedicationInput) -> dict:
    """Add a new medication to the tracking system."""
    result = db.add_medication(
        medicine_name=med.medicine_name,
        dosage=med.dosage,
        schedule=med.schedule,
        reminder_time=med.reminder_time,
        notes=med.notes
    )
    return {"message": f"Medication '{med.medicine_name}' added successfully", "data": result}


@app.get("/medications")
def list_medications() -> dict:
    """List all active medications."""
    meds = db.get_all_medications()
    return {"medications": meds, "count": len(meds)}


# ── Health Metrics Endpoints ──

@app.post("/record-metrics")
def record_metrics(metrics: HealthMetricsInput) -> dict:
    """Record daily health metrics."""
    result = db.add_health_metrics(
        metric_date=metrics.metric_date,
        steps=metrics.steps,
        calories=metrics.calories,
        sleep_hours=metrics.sleep_hours,
        heart_rate=metrics.heart_rate,
        weight=metrics.weight,
        blood_pressure=metrics.blood_pressure,
        water_intake=metrics.water_intake,
        notes=metrics.notes
    )
    return {"message": "Health metrics recorded", "data": result}


@app.get("/metrics-summary")
def metrics_summary(days: int = 7) -> dict:
    """Get a summary of recent health metrics."""
    metrics = db.get_recent_health_metrics(days)
    return {"metrics": metrics, "count": len(metrics), "days_requested": days}


# ── Health Goals Endpoints ──

@app.post("/add-health-goal")
def add_health_goal(goal: HealthGoalInput) -> dict:
    """Add a new health goal."""
    result = db.add_health_goal(
        goal_type=goal.goal_type,
        target_value=goal.target_value,
        unit=goal.unit,
        target_date=goal.target_date,
        notes=goal.notes
    )
    return {"message": f"Health goal '{goal.goal_type}' created", "data": result}


@app.get("/health-goals")
def list_health_goals() -> dict:
    """List all active health goals."""
    goals = db.get_active_health_goals()
    return {"goals": goals, "count": len(goals)}


# ── Privacy: Data Deletion Endpoint ──

@app.delete("/delete-health-data")
def delete_health_data() -> dict:
    """Delete all user health data. Supports privacy / data deletion rights."""
    result = db.delete_all_health_data()
    return {"message": "All health data has been deleted", "data": result}
