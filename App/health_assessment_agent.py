"""
===========================================
 AROGYA AI — Health Assessment Agent
===========================================
Replaces: CareerAssessmentAgent
Architecture: IDENTICAL to the friend's career_assessment_agent.py

Responsibilities:
  • Receive user health query
  • Use health_information_tool + health_metrics_tool + health_risk_tool
    to gather relevant information via RAG and health data
  • Generate an AROGYA AI HEALTH REPORT
"""

import os
import sys

# ── Ensure project root is on sys.path (works for direct execution & package import) ──
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage, ToolMessage
from dotenv import load_dotenv

load_dotenv()

# ── Import healthcare tools ──
from App.healthcare_tools import (
    health_information_tool,
    medication_information_tool,
    health_metrics_tool,
    health_risk_tool,
)


class HealthAssessmentAgent:
    """
    Health Assessment Agent — mirrors CareerAssessmentAgent.

    Attributes:
        tools           — list of bound tools
        tools_by_names  — dict {tool_name: tool_function}
        llm_with_tools  — LLM with tools bound via bind_tools()
    """

    def __init__(self):
        self.groq_key = os.getenv("GROQ_API_KEY")
        if not self.groq_key:
            raise ValueError("Missing GROQ_API_KEY environment variable")

        llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0.1,
            max_tokens=1024,
            api_key=self.groq_key
        )

        self.tools = [
            health_information_tool,
            medication_information_tool,
            health_metrics_tool,
            health_risk_tool,
        ]
        self.tools_by_names = {t.name: t for t in self.tools}

        self.llm_with_tools = llm.bind_tools(self.tools)

    # ── agent_node — mirrors CareerAssessmentAgent.agent_node ──
    def agent_node(self, state: dict) -> dict:
        messages = state["messages"]

        system_prompt = SystemMessage(content=(
            "You are an autonomous Health Assessment Agent for Arogya AI — an AI-Powered Healthcare Monitoring Assistant.\n"
            "Your instructions are strict:\n\n"
            "1. Use the available tools to gather relevant health information for the user's query.\n"
            "2. DO NOT ask the user for clarifications. Work with the information provided.\n"
            "3. If certain details are unavailable, proceed using ONLY what is available.\n"
            "4. Use `health_information_tool` to retrieve medical/health knowledge from the RAG knowledge base.\n"
            "   - DO NOT give generic queries. Be SPECIFIC.\n"
            "   - Example queries: 'What are the common causes associated with persistent headaches?',\n"
            "     'What warning signs are associated with hypertension?',\n"
            "     'What general preventive measures are recommended for diabetes?',\n"
            "     'What are common medication safety considerations for NSAIDs?'\n"
            "5. Use `medication_information_tool` to look up medication-specific information.\n"
            "6. Use `health_metrics_tool` with action='summary' to retrieve the user's recent health metrics.\n"
            "7. Use `health_risk_tool` to perform a basic rule-based health risk assessment when health data is available.\n"
            "8. Compile and output a final `AROGYA AI HEALTH REPORT` based on gathered information.\n\n"
            "SAFETY RULES:\n"
            "- Do NOT diagnose diseases or claim certainty about medical conditions.\n"
            "- Do NOT prescribe, recommend starting/stopping, or changing medication dosages.\n"
            "- Do NOT fabricate medical information or sources.\n"
            "- If the knowledge base lacks sufficient information, explicitly state that.\n"
            "- Recommend professional medical consultation for serious or uncertain concerns.\n"
            "- Highlight emergency warning signs when supported by reliable information.\n"
            "- Include this disclaimer: 'This information is for educational and health-monitoring "
            "purposes only and is not a substitute for professional medical advice.'\n\n"
            "Ensure the phrase `AROGYA AI HEALTH REPORT` is clearly printed at the start of your final report.\n\n"
            "The report should cover (where relevant):\n"
            "1. User Health Concern\n"
            "2. Available Health Information\n"
            "3. Relevant Medical Information\n"
            "4. Health Metrics Summary\n"
            "5. Possible Factors\n"
            "6. General Wellness Guidance\n"
            "7. Medication Information / Tracking\n"
            "8. Health Goals\n"
            "9. Warning Signs\n"
            "10. When Professional Medical Advice Should Be Considered"
        ))

        full_message = [system_prompt] + messages
        response = self.llm_with_tools.invoke(full_message)

        print("\n [HEALTH ASSESSMENT AGENT NODE OUTPUT]\n", response)
        return {"messages": [response]}

    # ── tool_node — mirrors CareerAssessmentAgent.tool_node ──
    def tool_node(self, state: dict) -> dict:
        messages = state["messages"]
        last_message = messages[-1]
        print("\n [HEALTH ASSESSMENT TOOL NODE INTERCEPT]\n", last_message)
        tool_outputs = []

        if hasattr(last_message, "tool_calls"):
            for tool_call in last_message.tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call["args"]
                tool_id = tool_call["id"]
                print(f"\n[EXECUTING TOOL] {tool_name} | Args: {tool_args} | ID: {tool_id}")

                tool_function = self.tools_by_names.get(tool_name)

                if tool_function:
                    tool_result = tool_function.invoke(tool_args)
                else:
                    tool_result = f"Error: Tool {tool_name} not found"

                tool_outputs.append(
                    ToolMessage(content=str(tool_result), tool_call_id=tool_id, name=tool_name)
                )

        print("\n [HEALTH ASSESSMENT TOOL NODE OUTPUT]\n", tool_outputs)
        return {"messages": tool_outputs}
