"""
===========================================
 AROGYA AI — Streamlit User Interface
===========================================
Patient-friendly interface for:
  • Health query input
  • Health report display
  • Health metrics recording
  • Medication tracking
  • Health insights
  • Warning / safety information
"""

import streamlit as st
import requests
import json
from datetime import date, datetime

# ── API Configuration ──
API_BASE = "http://localhost:8000"

# ── Page Configuration ──
st.set_page_config(
    page_title="Arogya AI — Healthcare Monitoring",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS for Premium Look ──
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    .main { font-family: 'Inter', sans-serif; }

    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    }

    .hero-title {
        text-align: center;
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00d2ff, #3a7bd5, #00d2ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }

    .hero-subtitle {
        text-align: center;
        font-size: 1.1rem;
        color: #a0aec0;
        margin-top: 0;
        margin-bottom: 2rem;
    }

    .metric-card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 16px;
        padding: 1.5rem;
        backdrop-filter: blur(10px);
        transition: transform 0.2s ease;
    }

    .metric-card:hover {
        transform: translateY(-2px);
    }

    .safety-banner {
        background: linear-gradient(135deg, rgba(255,107,107,0.1), rgba(255,107,107,0.05));
        border-left: 4px solid #ff6b6b;
        border-radius: 0 12px 12px 0;
        padding: 1rem 1.5rem;
        margin: 1rem 0;
        font-size: 0.9rem;
        color: #ffa8a8;
    }

    .success-banner {
        background: linear-gradient(135deg, rgba(81,207,102,0.1), rgba(81,207,102,0.05));
        border-left: 4px solid #51cf66;
        border-radius: 0 12px 12px 0;
        padding: 1rem 1.5rem;
        margin: 1rem 0;
    }

    div[data-testid="stSidebar"] {
        background: rgba(15, 12, 41, 0.95);
        border-right: 1px solid rgba(255,255,255,0.08);
    }

    .stButton > button {
        background: linear-gradient(135deg, #3a7bd5, #00d2ff);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.6rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }

    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 20px rgba(0,210,255,0.3);
    }
</style>
""", unsafe_allow_html=True)


def check_api_status():
    """Check if the FastAPI backend is running."""
    try:
        r = requests.get(f"{API_BASE}/health", timeout=3)
        return r.status_code == 200
    except Exception:
        return False


# ── Header ──
st.markdown('<h1 class="hero-title">🏥 AROGYA AI</h1>', unsafe_allow_html=True)
st.markdown('<p class="hero-subtitle">AI-Powered Healthcare Monitoring Assistant</p>', unsafe_allow_html=True)

# Safety disclaimer
st.markdown("""
<div class="safety-banner">
    ⚕️ <strong>Disclaimer:</strong> This information is for educational and health-monitoring
    purposes only and is not a substitute for professional medical advice.
    Always consult a qualified healthcare professional for medical concerns.
</div>
""", unsafe_allow_html=True)

# ── Sidebar ──
with st.sidebar:
    st.markdown("### 🏥 Arogya AI")
    st.markdown("---")

    api_status = check_api_status()
    if api_status:
        st.success("✅ API Connected")
    else:
        st.error("❌ API Offline — Start the FastAPI server")
        st.code("uvicorn App.main:app --reload", language="bash")

    st.markdown("---")
    page = st.radio(
        "Navigation",
        ["🔍 Health Query", "💊 Medication Tracker", "📊 Health Metrics", "🎯 Health Goals"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("### 📋 Sample Queries")
    sample_queries = [
        "What information is available about headaches?",
        "Help me track my medication schedule.",
        "Analyze my weekly fitness data.",
        "What should I monitor if I have poor sleep?",
        "Give me a summary of my health metrics.",
    ]
    for sq in sample_queries:
        if st.button(sq, key=f"sample_{sq[:20]}", use_container_width=True):
            st.session_state["prefill_query"] = sq


# ═══════════════════════════════════════════
#  PAGE: Health Query
# ═══════════════════════════════════════════
if page == "🔍 Health Query":
    st.markdown("## 🔍 Health Assessment & Monitoring")

    default_query = st.session_state.get("prefill_query", "")
    user_query = st.text_area(
        "Describe your health concern or question:",
        value=default_query,
        height=120,
        placeholder="e.g., I have been feeling tired and have a headache. What should I monitor?"
    )

    if st.button("🚀 Run Arogya AI Assessment", use_container_width=True):
        if not user_query.strip():
            st.warning("Please enter a health query.")
        elif not api_status:
            st.error("API is offline. Please start the FastAPI server first.")
        else:
            with st.spinner("🔄 Arogya AI is analyzing your query..."):
                try:
                    response = requests.post(
                        f"{API_BASE}/execute-workflow",
                        json={"query": user_query},
                        timeout=120
                    )
                    if response.status_code == 200:
                        result = response.json()
                        st.markdown("---")
                        st.markdown("### 📋 AROGYA AI HEALTH REPORT")
                        st.markdown(result.get("response", "No response received."))
                    else:
                        st.error(f"API Error: {response.status_code}")
                except requests.exceptions.Timeout:
                    st.error("Request timed out. The analysis may take longer for complex queries.")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

    # Clear prefill
    if "prefill_query" in st.session_state:
        del st.session_state["prefill_query"]


# ═══════════════════════════════════════════
#  PAGE: Medication Tracker
# ═══════════════════════════════════════════
elif page == "💊 Medication Tracker":
    st.markdown("## 💊 Medication Tracker")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Add Medication")
        med_name = st.text_input("Medicine Name", placeholder="e.g., Paracetamol")
        med_dosage = st.text_input("Dosage", placeholder="e.g., 500mg")
        med_schedule = st.text_input("Schedule", placeholder="e.g., Twice daily")
        med_reminder = st.text_input("Reminder Time", placeholder="e.g., 08:00, 20:00")
        med_notes = st.text_input("Notes (optional)", placeholder="e.g., Take after meals")

        if st.button("➕ Add Medication", use_container_width=True):
            if not med_name:
                st.warning("Please enter a medicine name.")
            elif not api_status:
                st.error("API is offline.")
            else:
                try:
                    r = requests.post(f"{API_BASE}/add-medication", json={
                        "medicine_name": med_name,
                        "dosage": med_dosage,
                        "schedule": med_schedule,
                        "reminder_time": med_reminder,
                        "notes": med_notes
                    })
                    if r.status_code == 200:
                        st.success(f"✅ {med_name} added successfully!")
                    else:
                        st.error("Failed to add medication.")
                except Exception as e:
                    st.error(f"Error: {e}")

    with col2:
        st.markdown("### Active Medications")
        if api_status:
            try:
                r = requests.get(f"{API_BASE}/medications")
                if r.status_code == 200:
                    meds = r.json().get("medications", [])
                    if meds:
                        for m in meds:
                            st.markdown(f"""
                            <div class="metric-card">
                                <strong>💊 {m.get('medicine_name', 'N/A')}</strong><br>
                                Dosage: {m.get('dosage', 'N/A')} | Schedule: {m.get('schedule', 'N/A')}<br>
                                Reminder: {m.get('reminder_time', 'N/A')} | Status: {m.get('adherence_status', 'active')}
                            </div>
                            """, unsafe_allow_html=True)
                            st.markdown("")
                    else:
                        st.info("No active medications. Add one to get started.")
            except Exception as e:
                st.error(f"Could not load medications: {e}")
        else:
            st.warning("API offline.")


# ═══════════════════════════════════════════
#  PAGE: Health Metrics
# ═══════════════════════════════════════════
elif page == "📊 Health Metrics":
    st.markdown("## 📊 Health Metrics")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Record Daily Metrics")
        m_date = st.date_input("Date", value=date.today())
        m_steps = st.number_input("Steps", min_value=0, value=0, step=100)
        m_calories = st.number_input("Calories", min_value=0, value=0, step=50)
        m_sleep = st.number_input("Sleep (hours)", min_value=0.0, value=0.0, step=0.5)
        m_hr = st.number_input("Heart Rate (bpm)", min_value=0, value=0, step=1)
        m_weight = st.number_input("Weight (kg)", min_value=0.0, value=0.0, step=0.1)
        m_bp = st.text_input("Blood Pressure", placeholder="e.g., 120/80")
        m_water = st.number_input("Water Intake (liters)", min_value=0.0, value=0.0, step=0.1)

        if st.button("📝 Record Metrics", use_container_width=True):
            if not api_status:
                st.error("API is offline.")
            else:
                try:
                    r = requests.post(f"{API_BASE}/record-metrics", json={
                        "metric_date": m_date.isoformat(),
                        "steps": m_steps,
                        "calories": m_calories,
                        "sleep_hours": m_sleep,
                        "heart_rate": m_hr,
                        "weight": m_weight,
                        "blood_pressure": m_bp,
                        "water_intake": m_water
                    })
                    if r.status_code == 200:
                        st.success("✅ Health metrics recorded!")
                    else:
                        st.error("Failed to record metrics.")
                except Exception as e:
                    st.error(f"Error: {e}")

    with col2:
        st.markdown("### Recent Metrics Summary")
        days = st.slider("Days to show", 1, 30, 7)
        if api_status:
            try:
                r = requests.get(f"{API_BASE}/metrics-summary", params={"days": days})
                if r.status_code == 200:
                    data = r.json()
                    metrics_list = data.get("metrics", [])
                    if metrics_list:
                        for m in metrics_list:
                            st.markdown(f"""
                            <div class="metric-card">
                                📅 <strong>{m.get('metric_date', 'N/A')}</strong><br>
                                🚶 Steps: {m.get('steps', 0)} | 🔥 Cal: {m.get('calories', 0)} |
                                😴 Sleep: {m.get('sleep_hours', 0)}h | ❤️ HR: {m.get('heart_rate', 0)} bpm
                            </div>
                            """, unsafe_allow_html=True)
                            st.markdown("")
                    else:
                        st.info("No metrics recorded yet.")
            except Exception as e:
                st.error(f"Could not load metrics: {e}")
        else:
            st.warning("API offline.")


# ═══════════════════════════════════════════
#  PAGE: Health Goals
# ═══════════════════════════════════════════
elif page == "🎯 Health Goals":
    st.markdown("## 🎯 Health Goals")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Set a New Goal")
        g_type = st.selectbox("Goal Type", [
            "daily_steps", "daily_calories", "sleep_hours",
            "weight_loss", "weight_gain", "water_intake", "exercise_minutes", "other"
        ])
        g_target = st.text_input("Target Value", placeholder="e.g., 10000")
        g_unit = st.text_input("Unit", placeholder="e.g., steps, kg, hours")
        g_date = st.date_input("Target Date", value=None)
        g_notes = st.text_input("Notes (optional)")

        if st.button("🎯 Create Goal", use_container_width=True):
            if not g_target:
                st.warning("Please enter a target value.")
            elif not api_status:
                st.error("API is offline.")
            else:
                try:
                    r = requests.post(f"{API_BASE}/add-health-goal", json={
                        "goal_type": g_type,
                        "target_value": g_target,
                        "unit": g_unit,
                        "target_date": g_date.isoformat() if g_date else "",
                        "notes": g_notes
                    })
                    if r.status_code == 200:
                        st.success(f"✅ Goal '{g_type}' created!")
                    else:
                        st.error("Failed to create goal.")
                except Exception as e:
                    st.error(f"Error: {e}")

    with col2:
        st.markdown("### Active Goals")
        if api_status:
            try:
                r = requests.get(f"{API_BASE}/health-goals")
                if r.status_code == 200:
                    goals = r.json().get("goals", [])
                    if goals:
                        for g in goals:
                            st.markdown(f"""
                            <div class="metric-card">
                                🎯 <strong>{g.get('goal_type', 'N/A')}</strong><br>
                                Target: {g.get('target_value', 'N/A')} {g.get('unit', '')} |
                                Status: {g.get('status', 'active')}<br>
                                By: {g.get('target_date', 'N/A')}
                            </div>
                            """, unsafe_allow_html=True)
                            st.markdown("")
                    else:
                        st.info("No active goals. Set one to get started!")
            except Exception as e:
                st.error(f"Could not load goals: {e}")
        else:
            st.warning("API offline.")


# ── Footer ──
st.markdown("---")
st.markdown("""
<div style="text-align:center; color:#718096; font-size:0.85rem;">
    <strong>Arogya AI</strong> — AI-Powered Healthcare Monitoring Assistant<br>
    ⚕️ This application is for educational purposes only. Not a substitute for professional medical advice.
</div>
""", unsafe_allow_html=True)
