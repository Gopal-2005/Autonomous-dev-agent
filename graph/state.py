"""
AgentState - Pydantic model defining the shared state between all agents

This is the central data structure that flows through the LangGraph pipeline.
All agents read from and write to this state.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class GeneratedFile(BaseModel):
    """Represents a single generated code file"""
    filename: str
    code: str
    language: str = "python"
    description: Optional[str] = None


class TestResult(BaseModel):
    """Represents test execution results"""
    test_name: str
    status: str  # "passed" or "failed"
    duration: float  # seconds
    error_message: Optional[str] = None
    output: Optional[str] = None


class RollbackDecision(BaseModel):
    """Represents a rollback decision by Critic Agent"""
    should_rollback: bool
    target_agent: Optional[str] = None  # which agent to rollback to
    reason: str
    severity: str  # "critical", "major", "minor"


class AgentState(BaseModel):
    """
    Shared state object for all agents in the LangGraph pipeline.
    
    This Pydantic model ensures:
    - Type safety between agents
    - Automatic validation
    - JSON serialization for storage
    - Clear contract between components
    """

    # ==================== INPUT SECTION ====================

    user_prompt: str = Field(
        ...,
        description="The original user request in natural language"
    )

    user_id: Optional[str] = Field(
        default=None,
        description="Unique identifier for the user/session"
    )

    timestamp_created: datetime = Field(
        default_factory=datetime.utcnow,
        description="When this request was created"
    )

    # ==================== AGENT OUTPUTS ====================

    # PM Agent output
    requirements_doc: Optional[str] = Field(
        default=None,
        description="Product Requirements Document from PM Agent"
    )

    requirements_metadata: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Structured features, scope, constraints from PM Agent"
    )

    # Architect Agent output
    technical_design: Optional[str] = Field(
        default=None,
        description="Technical Design Document from Architect Agent"
    )

    technical_metadata: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Database schema, API endpoints, tech choices from Architect"
    )

    api_endpoints: Optional[List[Dict[str, str]]] = Field(
        default=None,
        description="List of API endpoints (method, path, description)"
    )

    database_schema: Optional[str] = Field(
        default=None,
        description="Database schema and table definitions"
    )

    technology_choices: Optional[Dict[str, str]] = Field(
        default=None,
        description="Technology stack decisions (framework, ORM, auth, etc)"
    )

    # Coder Agent output
    generated_code: Optional[Dict[str, GeneratedFile]] = Field(
        default=None,
        description="Generated code files mapping (filename -> GeneratedFile)"
    )

    generated_files_list: Optional[List[str]] = Field(
        default=None,
        description="List of generated filenames for easy access"
    )

    # Reviewer Agent output
    review_feedback: Optional[str] = Field(
        default=None,
        description="Code review feedback from Reviewer Agent"
    )

    review_issues: Optional[List[Dict[str, str]]] = Field(
        default=None,
        description="Structured list of issues found (file, line, issue, severity)"
    )

    review_approved: bool = Field(
        default=False,
        description="Whether Reviewer Agent approved the code"
    )

    # Tester Agent output
    test_files: Optional[Dict[str, str]] = Field(
        default=None,
        description="Generated test files (test_name -> test_code)"
    )

    test_results: Optional[List[TestResult]] = Field(
        default=None,
        description="Results of running the tests"
    )

    test_summary: Optional[str] = Field(
        default=None,
        description="Summary of test execution (passed/failed/coverage)"
    )

    tests_passed: bool = Field(
        default=False,
        description="Whether all tests passed"
    )

    # Critic Agent output
    critic_feedback: Optional[str] = Field(
        default=None,
        description="Meta-review feedback from Critic Agent"
    )

    critic_approved: bool = Field(
        default=False,
        description="Whether Critic Agent gave final approval"
    )

    rollback_decision: Optional[RollbackDecision] = Field(
        default=None,
        description="If Critic decides to rollback, details go here"
    )

    # ==================== PIPELINE CONTROL ====================

    current_agent: Optional[str] = Field(
        default=None,
        description="Which agent is currently executing (pm, architect, coder, etc)"
    )

    current_step: int = Field(
        default=0,
        description="Step number in the pipeline"
    )

    execution_history: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Log of all agent executions in order"
    )

    # Retry logic
    retry_count: int = Field(
        default=0,
        description="How many times we've retried the current agent"
    )

    max_retries: int = Field(
        default=3,
        description="Maximum allowed retries before failing"
    )

    last_error: Optional[str] = Field(
        default=None,
        description="Error message from last failed agent execution"
    )

    # Approval flags
    approved_by_human_at_architect: bool = Field(
        default=False,
        description="Did user approve the architecture?"
    )

    approved_by_human_at_final: bool = Field(
        default=False,
        description="Did user approve the final codebase?"
    )

    awaiting_human_approval: bool = Field(
        default=False,
        description="Is pipeline waiting for human input?"
    )

    human_feedback: Optional[str] = Field(
        default=None,
        description="Feedback/changes requested by human"
    )

    # ==================== COMPLETION STATUS ====================

    pipeline_complete: bool = Field(
        default=False,
        description="Has the pipeline finished successfully?"
    )

    final_codebase_ready: bool = Field(
        default=False,
        description="Is the final codebase ready for delivery?"
    )

    final_output_path: Optional[str] = Field(
        default=None,
        description="Path where final codebase is stored"
    )

    # ==================== METADATA ====================

    model_name: str = Field(
        default="gemini-2.5-flash",
        description="Which LLM model is being used"
    )

    total_tokens_used: int = Field(
        default=0,
        description="Total tokens consumed across all agents"
    )

    total_execution_time: float = Field(
        default=0.0,
        description="Total time for entire pipeline in seconds"
    )

    class Config:
        """Pydantic config"""
        validate_assignment = True
        arbitrary_types_allowed = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
        }

    def add_execution_log(self, agent_name: str, status: str, duration: float, tokens: int = 0):
        """Log an agent's execution"""
        self.execution_history.append({
            "agent": agent_name,
            "status": status,
            "timestamp": datetime.utcnow().isoformat(),
            "duration": duration,
            "tokens": tokens,
        })

    def is_in_retry_loop(self) -> bool:
        """Check if we're in a retry situation"""
        return self.retry_count > 0 and self.retry_count < self.max_retries

    def should_give_up(self) -> bool:
        """Check if we've exceeded max retries"""
        return self.retry_count >= self.max_retries

    def reset_retries(self):
        """Reset retry counter"""
        self.retry_count = 0
        self.last_error = None
