"""
===========================================
 AROGYA AI — Health Monitoring Agent
===========================================
Replaces: JobSearchAgent
Architecture: IDENTICAL to the friend's job_search_agent.py

Responsibilities:
  • Receive the Health Assessment Report
  • Use medication_tracker_tool, fitness_summary_tool,
    health_information_tool to provide actionable monitoring guidance
  • Produce healthcare monitoring output with medication tracking,
    fitness summary, and wellness recommendations
"""

import os
import sys

# ── Ensure project root is on sys.path (works for direct execution & package import) ──
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, ToolMessage, HumanMessage
from langchain_core.tools import tool

load_dotenv()

# ── Import healthcare tools ──
from App.healthcare_tools import (
    health_information_tool,
    medication_tracker_tool,
    fitness_summary_tool,
    medication_information_tool,
)


class HealthMonitoringAgent:
    """
    Health Monitoring Agent — mirrors JobSearchAgent.

    Takes the Health Assessment Report produced by HealthAssessmentAgent
    and produces actionable health monitoring guidance including
    medication tracking, fitness insights, and wellness recommendations.
    """

    def __init__(self):
        llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0.1,
            max_tokens=1024,
            api_key=os.getenv("GROQ_API_KEY")
        )

        self.tool_list = [
            medication_tracker_tool,
            fitness_summary_tool,
            health_information_tool,
            medication_information_tool,
        ]
        self.tools_by_names = {t.name: t for t in self.tool_list}

        self.llm_with_tool = llm.bind_tools(self.tool_list)

    # ── agent_node — mirrors JobSearchAgent.agent_node ──
    def agent_node(self, state: dict) -> dict:
        # Extract the health report from prior messages (mirrors career_report extraction)
        health_report = ""
        for msg in state["messages"]:
            if msg.type == "ai" and not getattr(msg, "tool_calls", None):
                health_report = msg.content
                break

        # Collect monitoring tool history (mirrors job_search_history)
        monitoring_history = []
        for msg in state["messages"]:
            if getattr(msg, "tool_calls", None):
                monitoring_tool_names = {t.name for t in self.tool_list}
                if any(tc["name"] in monitoring_tool_names for tc in msg.tool_calls):
                    monitoring_history.append(msg)
            elif getattr(msg, "name", None) in {t.name for t in self.tool_list}:
                monitoring_history.append(msg)

        llm_input = [
            SystemMessage(content="""
You are an expert Health Monitoring Agent for Arogya AI — an AI-Powered Healthcare Monitoring Assistant.

Your task is to analyze the Health Assessment Report and provide actionable health monitoring guidance.

You have access to the following tools:

1. `medication_tracker_tool` — Manage medication schedules.
   - action = "add"   → Add a medication: data = {"medicine_name":"...", "dosage":"...", "schedule":"...", "reminder_time":"..."}
   - action = "list"  → List active medications
   - action = "update"→ Update adherence: data = {"id": 1, "status": "taken"}
   - action = "delete"→ Delete a medication: data = {"id": 1}

2. `fitness_summary_tool` — Get a fitness/activity summary for the last N days.
   - days = 7 (default)

3. `health_information_tool` — Look up health/medical information from the knowledge base.

4. `medication_information_tool` — Look up medication-specific information.

Based on the Health Assessment Report:
- Check if any medications should be tracked and use `medication_tracker_tool` to list or organize them.
- Use `fitness_summary_tool` to check recent fitness data.
- Look up any additional health information if needed.

SAFETY RULES:
- Do NOT prescribe medication or recommend dosage changes.
- Do NOT diagnose diseases.
- Always recommend consulting a healthcare professional for serious concerns.
- Include this disclaimer: "This information is for educational and health-monitoring purposes only and is not a substitute for professional medical advice."

Provide a well-structured response with:
- Health Monitoring Recommendations
- Medication Tracking Status
- Fitness / Activity Insights
- Wellness Tips
- When to Seek Professional Help
"""),
            HumanMessage(content=f"Here is the Health Assessment Report:\n\n{health_report}\n\n"
                                 f"Please provide health monitoring guidance and check medication/fitness status.")
        ]
        llm_input.extend(monitoring_history)

        response = self.llm_with_tool.invoke(llm_input)
        print("\n\n [HEALTH MONITORING AGENT NODE OUTPUT]\n", response)
        return {"messages": [response]}

    # ── tool_node — mirrors JobSearchAgent.tool_node ──
    def tool_node(self, state: dict) -> dict:
        messages = state["messages"]
        last_message = messages[-1]

        tool_outputs = []

        if hasattr(last_message, "tool_calls"):
            for tool_call in last_message.tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call["args"]
                tool_id = tool_call["id"]

                tool_function = self.tools_by_names.get(tool_name)

                if tool_function:
                    tool_result = tool_function.invoke(tool_args)
                else:
                    tool_result = f"Error: {tool_name} not found"

                tool_outputs.append(
                    ToolMessage(
                        content=f"{tool_name}_output: {str(tool_result)}",
                        tool_call_id=tool_id,
                        name=tool_name
                    )
                )
            print("\n\n [HEALTH MONITORING TOOL NODE OUTPUT]\n", tool_outputs)
            return {"messages": tool_outputs}


if __name__ == "__main__":
    print("\n--- Testing Health Monitoring Agent tools ---")
    # Quick tool test
    result = medication_tracker_tool.invoke({"action": "list", "data": "{}"})
    print("Medications:", result)
    result = fitness_summary_tool.invoke({"days": 7})
    print("Fitness:", result)
