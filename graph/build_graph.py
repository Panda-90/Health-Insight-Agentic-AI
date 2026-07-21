"""
graph/build_graph.py

Builds and compiles the LangGraph workflow for the HealthInsightAI system.
Defines the execution flow and self-improvement loop.
"""

from langgraph.graph import StateGraph, END

from graph.state import AgentState
from graph.nodes import (
    data_node,
    analysis_node,
    insight_node,
    recommendation_node,
    critic_node,
    should_continue,
)


def build_graph():

    workflow = StateGraph(AgentState)

    # Register Nodes
    workflow.add_node("data", data_node)
    workflow.add_node("analysis", analysis_node)
    workflow.add_node("insight", insight_node)
    workflow.add_node("recommendation", recommendation_node)
    workflow.add_node("critic", critic_node)

    # Entry Point
    workflow.set_entry_point("data")

    # Main Workflow
    workflow.add_edge("data", "analysis")
    workflow.add_edge("analysis", "insight")
    workflow.add_edge("insight", "recommendation")
    workflow.add_edge("recommendation", "critic")

    # Self-Improvement Loop
    workflow.add_conditional_edges(
        "critic",
        should_continue,
        {
            "retry": "insight",
            "end": END,
        },
    )

    return workflow.compile()