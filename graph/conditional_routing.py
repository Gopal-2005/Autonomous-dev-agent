"""
Conditional Routing Logic for LangGraph
Determines which agent runs next based on state
"""

from typing import Literal
from graph.state import AgentState


def route_after_pm(state: AgentState) -> Literal["architect_agent"]:
    """After PM agent, always go to Architect"""
    return "architect_agent"


def route_after_architect(state: AgentState) -> Literal["human_review", "end"]:
    """
    After Architect, wait for human approval
    In a real system, this would wait for user input
    """
    return "human_review"


def human_review_router(state: AgentState) -> Literal["coder_agent", "architect_agent", "end"]:
    """
    Route after human reviews architecture
    - If approved: go to coder
    - If changes requested: back to architect
    - If rejected: end
    """
    if state.approved_by_human_at_architect:
        return "coder_agent"
    elif state.human_feedback:
        return "architect_agent"
    else:
        return "end"


def route_after_coder(state: AgentState) -> Literal["reviewer_agent"]:
    """After Coder agent, always go to Reviewer"""
    return "reviewer_agent"


def route_after_reviewer(state: AgentState) -> Literal["tester_agent", "coder_agent"]:
    """
    After Reviewer:
    - If approved: go to tester
    - If issues found: back to coder
    """
    if state.review_approved:
        return "tester_agent"
    else:
        # Should we retry or end?
        if state.retry_count < state.max_retries:
            state.retry_count += 1
            return "coder_agent"
        else:
            return "end"


def route_after_tester(state: AgentState) -> Literal["critic_agent", "coder_agent"]:
    """
    After Tester:
    - If tests pass: go to critic
    - If tests fail: back to coder
    """
    if state.tests_passed:
        return "critic_agent"
    else:
        if state.retry_count < state.max_retries:
            state.retry_count += 1
            return "coder_agent"
        else:
            return "end"


def route_after_critic(state: AgentState) -> Literal["coder_agent", "final_review", "end"]:
    """
    After Critic:
    - If approved: go to final review
    - If rollback: go back to specified agent
    - If critical issues: end
    """
    if state.critic_approved and not state.rollback_decision:
        return "final_review"
    elif state.rollback_decision:
        if state.rollback_decision.should_rollback:
            if state.rollback_decision.target_agent == "coder":
                state.retry_count += 1
                return "coder_agent"
            elif state.rollback_decision.target_agent == "architect":
                state.retry_count += 1
                return "architect_agent"
    
    return "end"


def final_review_router(state: AgentState) -> Literal["end"]:
    """
    Final review - prepare output
    """
    state.awaiting_human_approval = False
    state.approved_by_human_at_final = True
    state.pipeline_complete = True
    state.final_codebase_ready = True
    
    return "end"
