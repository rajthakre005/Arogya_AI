"""
===========================================
 AROGYA AI - Simulation / Test Script
===========================================
Run this to test all components of Arogya AI
without needing the FastAPI server.

Usage:
    python tests/simulation.py
"""

import sys
import os
import io

# Fix Windows console encoding for emoji/unicode
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Ensure project root is on sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv
load_dotenv()


def test_database():
    """Test SQLite database operations."""
    print("\n" + "="*60)
    print("  TEST 1: Database (SQLite)")
    print("="*60)

    from App.database import (
        add_health_metrics, get_recent_health_metrics,
        add_medication, get_all_medications,
        add_health_goal, get_active_health_goals,
    )

    # Add a test metric
    result = add_health_metrics(
        metric_date="2026-08-08", steps=7500, calories=2000,
        sleep_hours=7.0, heart_rate=75, weight=70.0,
        blood_pressure="120/80", water_intake=2.5
    )
    print(f"  [OK] Health metric recorded: {result}")

    # Get recent metrics
    metrics = get_recent_health_metrics(3)
    print(f"  [OK] Recent metrics: {len(metrics)} records found")

    # Add a test medication
    result = add_medication(
        medicine_name="Test Vitamin C", dosage="500mg",
        schedule="Once daily", reminder_time="09:00"
    )
    print(f"  [OK] Medication added: {result}")

    # List medications
    meds = get_all_medications()
    print(f"  [OK] Active medications: {len(meds)} records")

    # Add a test goal
    result = add_health_goal(
        goal_type="daily_steps", target_value="10000",
        unit="steps", target_date="2026-09-01"
    )
    print(f"  [OK] Health goal added: {result}")

    goals = get_active_health_goals()
    print(f"  [OK] Active goals: {len(goals)} records")

    print("  [PASS] DATABASE TEST PASSED\n")


def test_rag_service():
    """Test RAG service initialization."""
    print("\n" + "="*60)
    print("  TEST 2: RAG Service (Chroma + Google Embeddings)")
    print("="*60)

    from App.rag_service import RAGService

    rag = RAGService()
    print(f"  [OK] RAGService initialized")
    print(f"  [OK] Persist dir: {rag.persist_dir}")
    print(f"  [OK] Collection: healthcare_collection")

    retriever = rag.get_retriever()
    print(f"  [OK] Retriever created")
    print("  [PASS] RAG SERVICE TEST PASSED\n")


def test_healthcare_tools():
    """Test healthcare tools."""
    print("\n" + "="*60)
    print("  TEST 3: Healthcare Tools (6 tools)")
    print("="*60)

    from App.healthcare_tools import ALL_HEALTHCARE_TOOLS

    print(f"  [OK] {len(ALL_HEALTHCARE_TOOLS)} tools loaded:")
    for t in ALL_HEALTHCARE_TOOLS:
        print(f"      - {t.name}")

    # Test health_risk_tool
    from App.healthcare_tools import health_risk_tool
    import json

    test_data = json.dumps({
        "heart_rate": 95, "sleep_hours": 4,
        "steps": 2000, "blood_pressure": "145/92"
    })
    result = health_risk_tool.invoke({"data": test_data})
    print(f"\n  [OK] health_risk_tool output (sample):")
    for line in str(result).split("\n")[:5]:
        print(f"      {line}")

    # Test fitness_summary_tool
    from App.healthcare_tools import fitness_summary_tool
    result = fitness_summary_tool.invoke({"days": 7})
    print(f"\n  [OK] fitness_summary_tool output:")
    for line in str(result).split("\n")[:4]:
        print(f"      {line}")

    # Test medication_tracker_tool
    from App.healthcare_tools import medication_tracker_tool
    result = medication_tracker_tool.invoke({"action": "list", "data": "{}"})
    print(f"\n  [OK] medication_tracker_tool (list):")
    for line in str(result).split("\n")[:4]:
        print(f"      {line}")

    # Test health_metrics_tool
    from App.healthcare_tools import health_metrics_tool
    result = health_metrics_tool.invoke({"action": "summary", "data": "{}"})
    print(f"\n  [OK] health_metrics_tool (summary):")
    for line in str(result).split("\n")[:4]:
        print(f"      {line}")

    print("  [PASS] HEALTHCARE TOOLS TEST PASSED\n")


def test_agents():
    """Test agent initialization."""
    print("\n" + "="*60)
    print("  TEST 4: Agents (HealthAssessment + HealthMonitoring)")
    print("="*60)

    from App.health_assessment_agent import HealthAssessmentAgent
    agent1 = HealthAssessmentAgent()
    print(f"  [OK] HealthAssessmentAgent initialized")
    print(f"      Tools: {list(agent1.tools_by_names.keys())}")
    print(f"      LLM with tools: {agent1.llm_with_tools is not None}")

    from App.health_monitoring_agent import HealthMonitoringAgent
    agent2 = HealthMonitoringAgent()
    print(f"  [OK] HealthMonitoringAgent initialized")
    print(f"      Tools: {list(agent2.tools_by_names.keys())}")
    print(f"      LLM with tools: {agent2.llm_with_tool is not None}")

    print("  [PASS] AGENTS TEST PASSED\n")


def test_workflow_init():
    """Test workflow compilation (without running it)."""
    print("\n" + "="*60)
    print("  TEST 5: LangGraph Workflow")
    print("="*60)

    from App.workflow import ExecuteWorkflow
    wf = ExecuteWorkflow()
    print(f"  [OK] ExecuteWorkflow initialized")
    print(f"  [OK] Workflow compiled successfully")
    print(f"  [OK] Workflow graph: {wf.workflow is not None}")
    print("  [PASS] WORKFLOW TEST PASSED\n")


def test_fastapi():
    """Test FastAPI app creation."""
    print("\n" + "="*60)
    print("  TEST 6: FastAPI App")
    print("="*60)

    from App.main import app
    routes = [r.path for r in app.routes]
    print(f"  [OK] FastAPI app loaded")
    print(f"  [OK] Routes: {routes}")
    print("  [PASS] FASTAPI TEST PASSED\n")


if __name__ == "__main__":
    print("\n" + "#"*60)
    print("#   AROGYA AI - SIMULATION / COMPONENT TEST")
    print("#   AI-Powered Healthcare Monitoring Assistant")
    print("#"*60)

    tests = [
        ("Database",         test_database),
        ("RAG Service",      test_rag_service),
        ("Healthcare Tools", test_healthcare_tools),
        ("Agents",           test_agents),
        ("Workflow",         test_workflow_init),
        ("FastAPI",          test_fastapi),
    ]

    passed = 0
    failed = 0

    for name, test_fn in tests:
        try:
            test_fn()
            passed += 1
        except Exception as e:
            print(f"  [FAIL] {name} FAILED: {e}")
            import traceback
            traceback.print_exc()
            failed += 1

    print("\n" + "="*60)
    print(f"  RESULTS: {passed} passed, {failed} failed, {passed + failed} total")
    print("="*60)

    if failed == 0:
        print("\n  ALL TESTS PASSED - Arogya AI is ready!\n")
    else:
        print(f"\n  WARNING: {failed} test(s) failed. Check errors above.\n")
