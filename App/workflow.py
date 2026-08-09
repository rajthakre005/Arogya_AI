"""
===========================================
 AROGYA AI — LangGraph Workflow
===========================================
Replaces: workflow.py (friend's job search workflow)
Architecture: IDENTICAL to the friend's StateGraph + conditional routing

Workflow:
  START
    ↓
  health_assessment          (HealthAssessmentAgent.agent_node)
    ↓ conditional
  health_assessment_tools    (HealthAssessmentAgent.tool_node)
    ↓ loops back to health_assessment
    ↓ OR
  health_monitoring          (HealthMonitoringAgent.agent_node)
    ↓ conditional
  health_monitoring_tools    (HealthMonitoringAgent.tool_node)
    ↓ loops back to health_monitoring
    ↓ OR
  END
"""

import os
import sys

# ── Ensure project root is on sys.path (works for direct execution & package import) ──
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from typing import TypedDict, Annotated, Literal
from langgraph.graph import START, END, StateGraph
from langgraph.graph.message import add_messages

# ── Import agents ──
from App.health_assessment_agent import HealthAssessmentAgent
from App.health_monitoring_agent import HealthMonitoringAgent

from langchain_core.messages import HumanMessage


# ── State definition — mirrors AgentState ──
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    health_report: str


# ── Routing functions — mirror route_assessment / route_job_search ──

def route_assessment(state: AgentState) -> Literal["health_assessment_tools", "health_monitoring"]:
    """
    If the last message has tool_calls → route to health_assessment_tools.
    Otherwise the assessment is complete → route to health_monitoring.
    """
    messages = state["messages"]
    last_message = messages[-1]

    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "health_assessment_tools"
    state["health_report"] = last_message.content
    return "health_monitoring"


def route_health_monitoring(state: AgentState) -> Literal["health_monitoring_tools", "__end__"]:
    """
    If the last message has tool_calls → route to health_monitoring_tools.
    Otherwise monitoring is complete → END.
    """
    messages = state["messages"]
    last_message = messages[-1]

    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "health_monitoring_tools"
    return "__end__"


# ── Workflow execution class — mirrors ExecuteWorkflow ──

class ExecuteWorkflow:
    """Builds and compiles the Arogya AI LangGraph workflow."""

    def __init__(self):
        assessment_agent = HealthAssessmentAgent()
        monitoring_agent = HealthMonitoringAgent()

        workflow_builder = StateGraph(AgentState)

        # ── Add nodes ──
        workflow_builder.add_node("health_assessment", assessment_agent.agent_node)
        workflow_builder.add_node("health_assessment_tools", assessment_agent.tool_node)

        workflow_builder.add_node("health_monitoring", monitoring_agent.agent_node)
        workflow_builder.add_node("health_monitoring_tools", monitoring_agent.tool_node)

        # ── Add edges ──
        workflow_builder.add_edge(START, "health_assessment")

        workflow_builder.add_conditional_edges(
            "health_assessment",
            route_assessment,
            {
                "health_assessment_tools": "health_assessment_tools",
                "health_monitoring": "health_monitoring"
            }
        )
        workflow_builder.add_edge("health_assessment_tools", "health_assessment")

        workflow_builder.add_conditional_edges(
            "health_monitoring",
            route_health_monitoring,
            {
                "health_monitoring_tools": "health_monitoring_tools",
                "__end__": END
            }
        )
        workflow_builder.add_edge("health_monitoring_tools", "health_monitoring")

        self.workflow = workflow_builder.compile()

    def run_workflow(self, user_query: str = None) -> dict:
        """
        Execute the Arogya AI workflow with a user health query.

        Args:
            user_query: The user's health question or concern.
        """
        if not user_query:
            user_query = (
                "Assess my health based on available data and provide "
                "a comprehensive health monitoring report."
            )

        input_data = {
            "messages": [HumanMessage(content=user_query)]
        }
        return self.workflow.invoke(input_data)


if __name__ == "__main__":
    print("\n\n ___________________________________AROGYA AI EXECUTION START________________________________")

    workflow = ExecuteWorkflow()

    # Sample test query
    test_query = "I have been feeling tired and have a headache for the last few days. What health information should I know and what should I monitor?"
    output = workflow.run_workflow(test_query)

    print("\n\n ___________________________________AROGYA AI EXECUTION ENDED________________________________")
    print(output["messages"][-1].content)
