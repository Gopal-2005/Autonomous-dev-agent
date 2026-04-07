"""
Coder Agent - Code Generation Agent
Generates actual code based on architecture using Gemini API
"""

import time
import json
from typing import Dict
import google.generativeai as genai
from graph.state import AgentState, GeneratedFile
from config import GEMINI_API_KEY, GEMINI_MODEL, GEMINI_TEMPERATURE, GEMINI_MAX_TOKENS


def coder_agent(state: AgentState) -> dict:
    """
    Coder Agent: Generates production-ready code
    
    Input: technical_design, technology_choices, requirements_doc
    Output: generated_code, generated_files_list
    """
    try:
        print(f"[Coder Agent] Starting coder agent...")
        
        # Configure Gemini API
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL)
        
        start_time = time.time()
        
        # Create coder prompt
        coder_prompt = f"""You are an expert Software Developer. Generate production-ready code based on:

User Request: {state.user_prompt}

Requirements: {state.requirements_doc}

Technical Design:
{state.technical_design}

Technology Stack:
{json.dumps(state.technology_choices, indent=2)}

API Endpoints:
{json.dumps(state.api_endpoints or [], indent=2)}

Your task is to generate the following files:
1. main.py - Application entry point
2. config.py - Configuration management
3. database.py - Database models and initialization
4. api.py - API routes implementation
5. utils.py - Utility functions

Generate COMPLETE, PRODUCTION-READY code. For each file, start with the filename in a comment and provide the full implementation.

Example format:
# FILE: main.py
[code here]

# FILE: config.py
[code here]

Focus on:
- Clean, readable code
- Proper error handling
- Input validation
- Security best practices
- RESTful API design
- Database transaction handling"""

        print("[Coder Agent] Calling Gemini API...")
        response = model.generate_content(
            coder_prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=GEMINI_TEMPERATURE,
                max_output_tokens=GEMINI_MAX_TOKENS * 2,  # Need extra tokens for code
            ),
        )
        
        code_response = response.text
        print(f"[Coder Agent] Received response ({len(code_response)} chars)")
        
        # Parse generated files
        generated_code = {}
        files = code_response.split("# FILE: ")
        
        for file_block in files[1:]:  # Skip first empty split
            lines = file_block.split("\n")
            filename = lines[0].strip()
            code = "\n".join(lines[1:]).strip()
            
            generated_code[filename] = GeneratedFile(
                filename=filename,
                code=code,
                language="python",
                description=f"Generated {filename}"
            )
        
        generated_files_list = list(generated_code.keys())
        
        duration = time.time() - start_time
        tokens_used = len(coder_prompt.split()) + len(code_response.split())  # Estimate
        print(f"[Coder Agent] Completed in {duration:.2f}s, tokens: {tokens_used}")
        
        return {
            "generated_code": generated_code,
            "generated_files_list": generated_files_list,
            "current_agent": "reviewer",
            "current_step": 3,
            "total_tokens_used": state.total_tokens_used + tokens_used,
            "execution_history": state.execution_history + [{"agent": "coder_agent", "status": "completed", "timestamp": time.time(), "duration": duration, "tokens": tokens_used}]
        }
        
    except Exception as e:
        print(f"[Coder Agent] ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return {
            "last_error": str(e),
            "current_agent": "coder",
            "current_step": 3
        }
