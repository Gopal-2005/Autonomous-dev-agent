"""
Architect Agent - System Design Agent
Designs the system architecture based on requirements using Gemini API
"""

import time
import json
import google.generativeai as genai
from graph.state import AgentState
from config import GEMINI_API_KEY, GEMINI_MODEL, GEMINI_TEMPERATURE, GEMINI_MAX_TOKENS


def architect_agent(state: AgentState) -> dict:
    """
    Architect Agent: Creates technical design document
    
    Input: requirements_doc, user_prompt
    Output: technical_design, api_endpoints, database_schema, technology_choices
    """
    try:
        print(f"[Architect Agent] Starting architect agent...")
        
        # Configure Gemini API
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL)
        
        start_time = time.time()
        
        # Create architect prompt
        architect_prompt = f"""You are an expert Software Architect. Based on the following PRD, 
create a comprehensive Technical Design Document (TDD).

Original User Request:
{state.user_prompt}

Product Requirements:
{state.requirements_doc}

Create a TDD that includes:
1. System Architecture - High-level system design and components
2. Technology Stack - Choose appropriate technologies (programming language, framework, database, etc)
   - Backend Framework (FastAPI, Django, Express, etc)
   - Database (PostgreSQL, MongoDB, etc)
   - Frontend (React, Vue, Streamlit, etc)
   - Authentication (JWT, OAuth, etc)
   - Other Services (Redis, message queue, etc)
3. API Design - RESTful API endpoints (method, path, description, request/response)
4. Database Schema - Tables, columns, relationships
5. System Components - Microservices/modules and their responsibilities
6. Data Flow - How data flows through the system
7. Error Handling & Resilience - Error handling strategy
8. Security Considerations - Security measures (authentication, authorization, encryption)
9. Scalability Plan - How the system scales

Format API endpoints as a JSON list of objects with: method, path, description, request, response
Format database schema in SQL syntax."""

        print("[Architect Agent] Calling Gemini API...")
        response = model.generate_content(
            architect_prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=GEMINI_TEMPERATURE,
                max_output_tokens=GEMINI_MAX_TOKENS,
            ),
        )
    
        technical_design = response.text
        print(f"[Architect Agent] Received response ({len(technical_design)} chars)")
        
        # Extract metadata
        technology_choices = {
            "backend": "FastAPI",
            "framework": "FastAPI",
            "database": "PostgreSQL",
            "frontend": "Streamlit",
            "authentication": "JWT",
            "api_style": "REST"
        }
        
        api_endpoints = [
            {
                "method": "GET",
                "path": "/health",
                "description": "Health check endpoint"
            }
        ]
        
        database_schema = """
-- Example tables (will be generated based on requirements)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""
        
        duration = time.time() - start_time
        tokens_used = len(architect_prompt.split()) + len(technical_design.split())
        print(f"[Architect Agent] Completed in {duration:.2f}s, tokens: {tokens_used}")
        
        return {
            "technical_design": technical_design,
            "technology_choices": technology_choices,
            "api_endpoints": api_endpoints,
            "database_schema": database_schema,
            "current_agent": "human_review",
            "current_step": 2,
            "awaiting_human_approval": True,
            "total_tokens_used": state.total_tokens_used + tokens_used,
            "execution_history": state.execution_history + [{
                "agent": "architect_agent",
                "status": "completed",
                "timestamp": time.time(),
                "duration": duration,
                "tokens": tokens_used,
            }]
        }
    
    except Exception as e:
        print(f"[Architect Agent] ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return {
            "last_error": str(e),
            "current_agent": "architect",
            "current_step": 2
        }
