"""
LangGraph StateGraph Builder
Constructs the multi-agent workflow graph
"""

from langgraph.graph import StateGraph, END
from graph.state import AgentState
from graph.conditional_routing import (
    route_after_pm,
    route_after_architect,
    human_review_router,
    route_after_coder,
    route_after_reviewer,
    route_after_tester,
    route_after_critic,
    final_review_router
)
from agents.pm_agent import pm_agent
from agents.architect_agent import architect_agent
from agents.coder_agent import coder_agent
from agents.reviewer_agent import reviewer_agent
from agents.tester_agent import tester_agent
from agents.critic_agent import critic_agent


def create_langgraph() -> StateGraph:
    """
    Create the LangGraph StateGraph for autonomous development
    
    Pipeline:
    PM -> Architect -> [Human Review] -> Coder -> Reviewer -> Tester -> Critic -> [Final Review] -> END
    """
    
    # Create the graph
    workflow = StateGraph(AgentState)
    
    # Add agent nodes
    workflow.add_node("pm_agent", pm_agent)
    workflow.add_node("architect_agent", architect_agent)
    workflow.add_node("coder_agent", coder_agent)
    workflow.add_node("reviewer_agent", reviewer_agent)
    workflow.add_node("tester_agent", tester_agent)
    workflow.add_node("critic_agent", critic_agent)
    
    # Add checkpoint nodes (human interaction points)
    def human_review_node(state: AgentState) -> dict:
        """Checkpoint node for human review of architecture"""
        # In a real system, this would expose UI for approval
        # For now, auto-approve
        state.approved_by_human_at_architect = True
        return {"approved_by_human_at_architect": True}
    
    def final_review_node(state: AgentState) -> dict:
        """Checkpoint node for final human review"""
        state.awaiting_human_approval = False
        return {"awaiting_human_approval": False}
    
    workflow.add_node("human_review", human_review_node)
    workflow.add_node("final_review", final_review_node)
    
    # Set entry point
    workflow.set_entry_point("pm_agent")
    
    # Add edges with conditional routing
    workflow.add_conditional_edges(
        "pm_agent",
        route_after_pm,
        {
            "architect_agent": "architect_agent"
        }
    )
    
    workflow.add_conditional_edges(
        "architect_agent",
        route_after_architect,
        {
            "human_review": "human_review",
            "end": END
        }
    )
    
    workflow.add_conditional_edges(
        "human_review",
        human_review_router,
        {
            "coder_agent": "coder_agent",
            "architect_agent": "architect_agent",
            "end": END
        }
    )
    
    workflow.add_conditional_edges(
        "coder_agent",
        route_after_coder,
        {
            "reviewer_agent": "reviewer_agent"
        }
    )
    
    workflow.add_conditional_edges(
        "reviewer_agent",
        route_after_reviewer,
        {
            "tester_agent": "tester_agent",
            "coder_agent": "coder_agent",
            "end": END
        }
    )
    
    workflow.add_conditional_edges(
        "tester_agent",
        route_after_tester,
        {
            "critic_agent": "critic_agent",
            "coder_agent": "coder_agent",
            "end": END
        }
    )
    
    workflow.add_conditional_edges(
        "critic_agent",
        route_after_critic,
        {
            "coder_agent": "coder_agent",
            "architect_agent": "architect_agent",
            "final_review": "final_review",
            "end": END
        }
    )
    
    workflow.add_conditional_edges(
        "final_review",
        final_review_router,
        {
            "end": END
        }
    )
    
    # Compile the graph
    return workflow.compile()


# Singleton graph instance
_graph = None


def get_graph():
    """Get or create the compiled graph"""
    global _graph
    if _graph is None:
        _graph = create_langgraph()
    return _graph


if __name__ == "__main__":
    # Test graph creation
    graph = create_langgraph()
    print("LangGraph created successfully!")
    print("Graph nodes:", list(graph.nodes.keys()))
