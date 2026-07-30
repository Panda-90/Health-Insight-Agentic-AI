"""
graph/nodes.py
Prottek Agent-ke ekta "node function" banano hocche — LangGraph ei function
gulo-i call korbe, State niye State update kore return korbe.
"""
from graph.state import AgentState
from agents.data_agent import DentalDataAgent
from agents.analysis_agent import AnalysisAgent
from agents.insight_agent import InsightAgent
from agents.recommendation_agent import RecommendationAgent
from agents.critic_agent import CriticAgent

MAX_ITERATIONS = 3
PASS_THRESHOLD = 8


def data_node(state: AgentState) -> AgentState:
    agent = DentalDataAgent(csv_path=state.get("dataset_path", "data/dental.csv"))
    state["records"] = agent.records
    print(f"[Data Agent] Loaded {len(agent.records)} records")
    return state


def analysis_node(state: AgentState) -> AgentState:
    agent = AnalysisAgent(state["records"])
    state["analysis_result"] = agent.run()
    print("[Analysis Agent] Analysis complete")
    return state


def insight_node(state: AgentState) -> AgentState:
    feedback = state.get("critic_feedback", "")
    agent = InsightAgent(state["analysis_result"])
    state["insights"] = agent.run(feedback=feedback)
    print(f"[Insight Agent] Insights generated (iteration {state.get('iteration', 0)})")
    return state


def recommendation_node(state: AgentState) -> AgentState:
    feedback = state.get("critic_feedback", "")
    agent = RecommendationAgent(state["insights"])
    state["recommendations"] = agent.run(feedback=feedback)
    print("[Recommendation Agent] Recommendations generated")
    return state


def critic_node(state: AgentState) -> AgentState:
    agent = CriticAgent(state["insights"], state["recommendations"])
    result = agent.run()

    state["critic_score"] = result.get("overall_score", 0)
    state["critic_verdict"] = result.get("verdict", "FAIL")
    state["critic_feedback"] = result.get("feedback", "")
    state["iteration"] = state.get("iteration", 0) + 1

    print(f"[Critic Agent] Score: {state['critic_score']}/10, "
          f"Verdict: {state['critic_verdict']} (iteration {state['iteration']})")
    return state


def should_continue(state: AgentState) -> str:
    """Conditional edge: PASS hole ba max iteration pouchale END, nahole retry."""
    if state.get("critic_score", 0) >= PASS_THRESHOLD:
        return "end"
    if state.get("iteration", 0) >= MAX_ITERATIONS:
        print("[Loop Control] Max iterations reached, stopping anyway.")
        return "end"
    return "retry"