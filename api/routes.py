"""
FastAPI Routes - REST API endpoints for the autonomous agent system
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, WebSocket
from pydantic import BaseModel
from typing import Optional, Dict, Any
import uuid
import asyncio
from datetime import datetime

from graph.state import AgentState
from graph.builder import get_graph
from tools import get_generator

app = FastAPI(
    title="Autonomous Dev Agent API",
    description="REST API for autonomous code generation and review system",
    version="1.0.0"
)

# Store active sessions
active_sessions: Dict[str, AgentState] = {}


class UserRequest(BaseModel):
    """User request to generate code"""
    prompt: str
    user_id: Optional[str] = None


class PipelineResponse(BaseModel):
    """Response from pipeline execution"""
    session_id: str
    status: str
    message: str
    current_agent: Optional[str] = None
    progress: int  # 0-100%


class PipelineStatus(BaseModel):
    """Status of pipeline execution"""
    session_id: str
    status: str
    current_agent: Optional[str]
    current_step: int
    execution_history: list
    pipeline_complete: bool
    final_codebase_ready: bool


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.post("/pipeline/start")
async def start_pipeline(request: UserRequest, background_tasks: BackgroundTasks):
    """
    Start a new code generation pipeline
    
    Returns:
        session_id for tracking the pipeline execution
    """
    try:
        session_id = str(uuid.uuid4())
        
        # Create initial state
        state = AgentState(
            user_prompt=request.prompt,
            user_id=request.user_id or session_id
        )
        
        # Store session
        active_sessions[session_id] = state
        
        # Run pipeline in background
        background_tasks.add_task(run_pipeline, session_id)
        
        return PipelineResponse(
            session_id=session_id,
            status="started",
            message=f"Pipeline started with session ID: {session_id}",
            current_agent="pm",
            progress=0
        )
    except Exception as e:
        print(f"ERROR in start_pipeline: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error starting pipeline: {str(e)}"
        )


async def run_pipeline(session_id: str):
    """Run the entire pipeline for a session"""
    try:
        print(f"[Pipeline] Starting pipeline execution for session {session_id}")
        state = active_sessions[session_id]
        graph = get_graph()
        
        # Convert state to dict with proper JSON serialization
        state_dict = state.dict(by_alias=True)
        
        print(f"[Pipeline] Invoking graph with state: user_prompt='{state.user_prompt[:50]}...'")
        
        # Execute the graph
        config = {
            "configurable": {"session_id": session_id},
            "recursion_limit": 100  # Increased from default 25 to handle retries
        }
        result = graph.invoke(state_dict, config)
        
        print(f"[Pipeline] Graph execution completed. Result keys: {result.keys()}")
        
        # Store result
        active_sessions[session_id] = AgentState(**result)
        print(f"[Pipeline] Pipeline execution complete for session {session_id}")
        
    except Exception as e:
        print(f"[Pipeline] ERROR in run_pipeline: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        
        try:
            state = active_sessions[session_id]
            state.last_error = str(e)
            state.pipeline_complete = False
            active_sessions[session_id] = state
        except:
            pass


@app.get("/pipeline/{session_id}/status")
async def get_pipeline_status(session_id: str):
    """Get status of a pipeline execution"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    state = active_sessions[session_id]
    
    # Calculate progress
    progress = (state.current_step / 6) * 100 if state.current_step > 0 else 0
    
    return PipelineStatus(
        session_id=session_id,
        status="complete" if state.pipeline_complete else "in_progress",
        current_agent=state.current_agent,
        current_step=state.current_step,
        execution_history=state.execution_history,
        pipeline_complete=state.pipeline_complete,
        final_codebase_ready=state.final_codebase_ready
    )


@app.get("/pipeline/{session_id}/output")
async def get_pipeline_output(session_id: str):
    """Get generated code files"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    state = active_sessions[session_id]
    
    if not state.generated_code:
        raise HTTPException(status_code=400, detail="Code generation not yet complete")
    
    return {
        "session_id": session_id,
        "files": {
            filename: {
                "language": file.language,
                "description": file.description,
                "code_preview": file.code[:200] + "..." if len(file.code) > 200 else file.code
            }
            for filename, file in state.generated_code.items()
        },
        "total_files": len(state.generated_code),
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/pipeline/{session_id}/code/{filename}")
async def get_code_file(session_id: str, filename: str):
    """Get specific generated code file"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    state = active_sessions[session_id]
    
    if not state.generated_code or filename not in state.generated_code:
        raise HTTPException(status_code=404, detail="File not found")
    
    file_obj = state.generated_code[filename]
    
    return {
        "filename": filename,
        "language": file_obj.language,
        "code": file_obj.code
    }


@app.post("/pipeline/{session_id}/approve")
async def approve_architecture(session_id: str):
    """Approve architecture to proceed to coding"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    state = active_sessions[session_id]
    state.approved_by_human_at_architect = True
    state.awaiting_human_approval = False
    
    return {
        "session_id": session_id,
        "message": "Architecture approved, proceeding to code generation"
    }


@app.post("/pipeline/{session_id}/reject")
async def reject_and_revise(session_id: str, feedback: str):
    """Reject current output and request revision"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    state = active_sessions[session_id]
    state.human_feedback = feedback
    
    return {
        "session_id": session_id,
        "message": "Feedback recorded, revising..."
    }


@app.get("/sessions")
async def list_sessions():
    """List all active sessions"""
    return {
        "total_sessions": len(active_sessions),
        "sessions": [
            {
                "session_id": sid,
                "user_id": state.user_id,
                "status": "complete" if state.pipeline_complete else "in_progress",
                "current_agent": state.current_agent,
                "created": state.timestamp_created.isoformat()
            }
            for sid, state in active_sessions.items()
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
