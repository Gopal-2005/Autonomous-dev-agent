"""
Critic Agent - Meta-Review and Quality Gate Agent
Final review and decision making using Gemini API
"""

import time
import json
import google.generativeai as genai
from graph.state import AgentState, RollbackDecision
from config import GEMINI_API_KEY, GEMINI_MODEL, GEMINI_TEMPERATURE, GEMINI_MAX_TOKENS


def critic_agent(state: AgentState) -> dict:
    """
    Critic Agent: Final meta-review and approval
    
    Input: All previous agent outputs
    Output: critic_approved, rollback_decision
    """
    try:
        print(f"[Critic Agent] Starting critic agent...")
        
        # Configure Gemini API
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL)
        
        start_time = time.time()
        
        # Create critic prompt
        critic_prompt = f"""You are an expert Software Architect and Project Lead. Perform a final meta-review.

User Request: {state.user_prompt}

Requirements Document:
{state.requirements_doc}

Technical Design:
{state.technical_design}

Code Review Feedback:
{state.review_feedback}

Review Issues Found: {len(state.review_issues or [])}
Review Approved: {state.review_approved}

Test Summary:
{state.test_summary}
Tests Passed: {state.tests_passed}

Generated Files:
{json.dumps(state.generated_files_list or [], indent=2)}

Perform a comprehensive meta-review that evaluates:

1. Requirement Coverage
   - Does the solution meet all requirements?
   - Are all user stories addressed?

2. Architecture Quality
   - Is the architecture sound?
   - Are technology choices appropriate?

3. Code Quality
   - Are review feedback items acceptable?
   - Can they be addressed in iteration?

4. Test Coverage
   - Do tests cover critical paths?
   - Are test results valid?

5. Delivery Readiness
   - Is the solution production-ready?
   - What are remaining concerns?

6. Risk Assessment
   - What are potential issues?
   - Any security/performance concerns?

Provide your assessment and final decision:
- APPROVE: Solution is ready for delivery
- APPROVE_WITH_NOTES: Ready but note items for improvement
- NEEDS_REVISION: Significant issues need fixing
- ROLLBACK: Critical issues require going back to earlier stage

If rollback needed, specify:
- Which agent to go back to (coder, reviewer, architect)
- Reason for rollback
- Severity (critical, major, minor)
"""

        print("[Critic Agent] Calling Gemini API...")
        response = model.generate_content(
            critic_prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=GEMINI_TEMPERATURE,
                max_output_tokens=GEMINI_MAX_TOKENS,
            ),
        )
        
        critic_feedback = response.text
        print(f"[Critic Agent] Received response ({len(critic_feedback)} chars)")
        
        # Determine approval and rollback decision
        # Auto-approve by default (only false if explicitly rejected)
        critic_approved = "reject" not in critic_feedback.lower()
        
        rollback_decision = None
        if "ROLLBACK" in critic_feedback.upper():
            rollback_decision = RollbackDecision(
                should_rollback=True,
                target_agent="coder",
                reason="Critical issues identified requiring code regeneration",
                severity="critical"
            )
        
        duration = time.time() - start_time
        tokens_used = len(critic_prompt.split()) + len(critic_feedback.split())  # Estimate
        print(f"[Critic Agent] Completed in {duration:.2f}s, tokens: {tokens_used}")
        
        return {
            "critic_feedback": critic_feedback,
            "critic_approved": critic_approved,
            "rollback_decision": rollback_decision,
            "pipeline_complete": critic_approved and not rollback_decision,
            "final_codebase_ready": critic_approved and not rollback_decision,
            "current_agent": "end" if critic_approved else "coder",
            "current_step": 6,
            "total_tokens_used": state.total_tokens_used + tokens_used,
            "execution_history": state.execution_history + [{"agent": "critic_agent", "status": "completed", "timestamp": time.time(), "duration": duration, "tokens": tokens_used}]
        }
        
    except Exception as e:
        print(f"[Critic Agent] ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return {
            "last_error": str(e),
            "current_agent": "critic",
            "current_step": 6
        }
