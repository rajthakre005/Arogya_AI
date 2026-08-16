"""
===========================================
 AROGYA AI — Health Monitoring Agent
===========================================
Responsibilities:
  • Receive the Health Assessment Report
  • Use medication_tracker_tool, fitness_summary_tool,
    health_information_tool to provide actionable monitoring guidance
  • Produce healthcare monitoring output
"""

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, ToolMessage, HumanMessage

from backend.config import settings
from backend.services.healthcare_tools import (
    health_information_tool,
    medication_tracker_tool,
    fitness_summary_tool,
    medication_information_tool,
)


class HealthMonitoringAgent:
    """
    Health Monitoring Agent.

    Takes the Health Assessment Report produced by HealthAssessmentAgent
    and produces actionable health monitoring guidance including
    medication tracking, fitness insights, and wellness recommendations.
    """

    def __init__(self):
        llm = ChatGroq(
            model=settings.LLM_MODEL,
            temperature=settings.LLM_TEMPERATURE,
            max_tokens=settings.LLM_MAX_TOKENS,
            api_key=settings.GROQ_API_KEY
        )

        self.tool_list = [
            medication_tracker_tool,
            fitness_summary_tool,
            health_information_tool,
            medication_information_tool,
        ]
        self.tools_by_names = {t.name: t for t in self.tool_list}
        self.llm_with_tool = llm.bind_tools(self.tool_list)

    def agent_node(self, state: dict) -> dict:
        health_report = ""
        for msg in state["messages"]:
            if msg.type == "ai" and not getattr(msg, "tool_calls", None):
                health_report = msg.content
                break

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
   - action = "add"   → Add a medication
   - action = "list"  → List active medications
   - action = "update"→ Update adherence
   - action = "delete"→ Delete a medication

2. `fitness_summary_tool` — Get a fitness/activity summary for the last N days.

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
        print(f"\n\n [HEALTH MONITORING AGENT NODE COMPLETED] Response type: {type(response)}")
        return {"messages": [response]}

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
            print(f"\n\n [HEALTH MONITORING TOOL NODE COMPLETED] Count: {len(tool_outputs)}")
            return {"messages": tool_outputs}
