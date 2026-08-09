"""
===========================================
 AROGYA AI — App Package
===========================================
AI-Powered Healthcare Monitoring Assistant

This __init__.py ensures the App directory and project root
are on sys.path, so all modules can use clean imports like:

    from App.rag_service import RAGService
    from App.healthcare_tools import health_information_tool
    from App.health_assessment_agent import HealthAssessmentAgent
    from App.health_monitoring_agent import HealthMonitoringAgent
    from App.workflow import ExecuteWorkflow
    from App import database as db

No try/except ImportError needed anywhere.
"""

import os
import sys

# ── Ensure both the App dir and project root are on sys.path ──
# This lets imports work regardless of how you run the code:
#   - python App/workflow.py        (direct file execution)
#   - uvicorn App.main:app          (module-style from project root)
#   - streamlit run streamlit_app.py

_APP_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_DIR = os.path.dirname(_APP_DIR)

if _PROJECT_DIR not in sys.path:
    sys.path.insert(0, _PROJECT_DIR)
if _APP_DIR not in sys.path:
    sys.path.insert(0, _APP_DIR)
