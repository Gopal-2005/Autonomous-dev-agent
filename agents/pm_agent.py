"""
PM Agent - Product Manager Agent
Generates requirements document from user prompt using Gemini API
"""

import time
import google.generativeai as genai
from graph.state import AgentState
from config import GEMINI_API_KEY, GEMINI_MODEL, GEMINI_TEMPERATURE, GEMINI_MAX_TOKENS


def pm_agent(state: AgentState) -> dict:
    """
    PM Agent: Takes user request and generates comprehensive PRD
    
    Input: user_prompt
    Output: requirements_doc, requirements_metadata
    """
    try:
        print(f"[PM Agent] Starting PM agent with prompt: {state.user_prompt[:50]}...")
        
        # Configure Gemini API
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL)
        
        start_time = time.time()
        
        # Create PM prompt
        pm_prompt = f"""You are an expert Product Manager. Your task is to create a comprehensive 
Product Requirements Document (PRD) from a user's request.

User Request:
{state.user_prompt}

Generate a detailed PRD that includes:
1. Executive Summary - High level overview
2. Problem Statement - What problem are we solving?
3. User Stories - At least 3-5 user stories
4. Functional Requirements - Key features and functionality
5. Non-Functional Requirements - Performance, security, scalability
6. Success Metrics - How do we measure success?
7. Scope & Constraints - What's in/out of scope? Any constraints?
8. Dependencies - External dependencies or third-party services needed?

Format the response as a structured PRD document."""

        print("[PM Agent] Calling Gemini API...")
        response = model.generate_content(
            pm_prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=GEMINI_TEMPERATURE,
                max_output_tokens=GEMINI_MAX_TOKENS,
            ),
        )
        
        requirements_doc = response.text
        print(f"[PM Agent] Received response ({len(requirements_doc)} chars)")
        
        # Parse metadata from response
        requirements_metadata = {
            "user_stories": [],
            "functional_requirements": [],
            "non_functional_requirements": [],
            "success_metrics": [],
            "scope": "",
            "constraints": [],
            "dependencies": []
        }
        
        duration = time.time() - start_time
        # For Gemini, we estimate tokens (more accurate counting would need API response)
        tokens_used = len(pm_prompt.split()) + len(requirements_doc.split())
        
        print(f"[PM Agent] Completed in {duration:.2f}s, tokens: {tokens_used}")
        
        # Return state updates
        return {
            "requirements_doc": requirements_doc,
            "requirements_metadata": requirements_metadata,
            "current_agent": "architect",
            "current_step": 1,
            "total_tokens_used": state.total_tokens_used + tokens_used,
            "execution_history": state.execution_history + [{
                "agent": "pm_agent",
                "status": "completed",
                "timestamp": time.time(),
                "duration": duration,
                "tokens": tokens_used,
            }]
        }
        
    except Exception as e:
        print(f"[PM Agent] ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return {
            "last_error": str(e),
            "current_agent": "pm",
            "current_step": 0
        }
