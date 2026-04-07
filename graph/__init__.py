"""Graph package - LangGraph state machine and orchestration"""

from graph.state import AgentState, GeneratedFile, TestResult, RollbackDecision

# Lazy imports for LangGraph extensions (requires langgraph to be installed)
def get_graph():
    """Get compiled graph - lazy import"""
    from graph.builder import get_graph as _get_graph
    return _get_graph()

def create_langgraph():
    """Create new graph - lazy import"""
    from graph.builder import create_langgraph as _create_langgraph
    return _create_langgraph()

__all__ = [
    "AgentState",
    "GeneratedFile",
    "TestResult",
    "RollbackDecision",
    "create_langgraph",
    "get_graph",
]
