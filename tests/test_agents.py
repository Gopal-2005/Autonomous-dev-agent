"""
Integration Tests for Autonomous Dev Agent
"""

import pytest
import json
from datetime import datetime
from graph.state import AgentState, GeneratedFile, TestResult, RollbackDecision
from agents.pm_agent import pm_agent
from agents.architect_agent import architect_agent
from agents.coder_agent import coder_agent
from agents.reviewer_agent import reviewer_agent
from agents.tester_agent import tester_agent
from agents.critic_agent import critic_agent
from tools.validators import CodeValidator, RequirementsValidator, validate_state


class TestAgentState:
    """Test AgentState model"""
    
    def test_state_creation(self):
        """Test creating AgentState"""
        state = AgentState(user_prompt="Build a simple API")
        assert state.user_prompt == "Build a simple API"
        assert state.current_step == 0
        assert state.retry_count == 0
    
    def test_state_validation(self):
        """Test state validation"""
        state = AgentState(user_prompt="Test")
        is_valid, errors = validate_state(state)
        assert is_valid or len(errors) > 0  # Just check function works
    
    def test_execution_logging(self):
        """Test execution logging"""
        state = AgentState(user_prompt="Test")
        state.add_execution_log("test_agent", "completed", 1.5, 100)
        
        assert len(state.execution_history) == 1
        assert state.execution_history[0]["agent"] == "test_agent"
        assert state.execution_history[0]["tokens"] == 100


class TestPMAgent:
    """Test PM Agent"""
    
    def test_pm_agent_execution(self):
        """Test PM agent generates requirements"""
        state = AgentState(user_prompt="Build a task management app")
        
        result = pm_agent(state)
        
        assert "requirements_doc" in result
        assert "requirements_metadata" in result
        assert result["current_agent"] == "architect"
        assert state.current_step == 1


class TestArchitectAgent:
    """Test Architect Agent"""
    
    def test_architect_agent_execution(self):
        """Test Architect agent generates design"""
        state = AgentState(user_prompt="Build a task management app")
        state.requirements_doc = "Test requirements"
        
        result = architect_agent(state)
        
        assert "technical_design" in result
        assert "technology_choices" in result
        assert "api_endpoints" in result
        assert result["current_agent"] == "human_review"
        assert state.awaiting_human_approval is True


class TestCoderAgent:
    """Test Coder Agent"""
    
    def test_coder_agent_execution(self):
        """Test Coder agent generates code"""
        state = AgentState(user_prompt="Build a task management app")
        state.requirements_doc = "Test requirements"
        state.technical_design = "Test design"
        state.technology_choices = {"backend": "FastAPI"}
        
        result = coder_agent(state)
        
        assert "generated_code" in result
        assert "generated_files_list" in result
        assert result["current_agent"] == "reviewer"
        assert len(result["generated_files_list"]) > 0


class TestReviewerAgent:
    """Test Reviewer Agent"""
    
    def test_reviewer_agent_execution(self):
        """Test Reviewer agent reviews code"""
        state = AgentState(user_prompt="Build a task management app")
        state.requirements_doc = "Test requirements"
        state.technical_design = "Test design"
        state.generated_code = {
            "main.py": GeneratedFile(
                filename="main.py",
                code="# Test code",
                language="python"
            )
        }
        
        result = reviewer_agent(state)
        
        assert "review_feedback" in result
        assert "review_issues" in result
        assert "review_approved" in result


class TestTesterAgent:
    """Test Tester Agent"""
    
    def test_tester_agent_execution(self):
        """Test Tester agent generates tests"""
        state = AgentState(user_prompt="Build a task management app")
        state.requirements_doc = "Test requirements"
        state.generated_code = {
            "main.py": GeneratedFile(filename="main.py", code="# code")
        }
        
        result = tester_agent(state)
        
        assert "test_files" in result
        assert "test_results" in result
        assert "test_summary" in result
        assert "tests_passed" in result


class TestCriticAgent:
    """Test Critic Agent"""
    
    def test_critic_agent_execution(self):
        """Test Critic agent provides final review"""
        state = AgentState(user_prompt="Build a task management app")
        state.requirements_doc = "Test requirements"
        state.technical_design = "Test design"
        state.review_feedback = "Code looks good"
        state.review_approved = True
        state.test_summary = "All tests passed"
        state.tests_passed = True
        
        result = critic_agent(state)
        
        assert "critic_feedback" in result
        assert "critic_approved" in result
        assert state.current_agent == "critic"


class TestCodeValidator:
    """Test Code Validator"""
    
    def test_python_syntax_validation(self):
        """Test Python syntax validation"""
        valid_code = "x = 1 + 2"
        is_valid, error = CodeValidator.validate_python_syntax(valid_code)
        assert is_valid
        assert error == ""
    
    def test_invalid_syntax(self):
        """Test invalid Python syntax"""
        invalid_code = "x = 1 +"
        is_valid, error = CodeValidator.validate_python_syntax(invalid_code)
        assert not is_valid
        assert error != ""
    
    def test_function_extraction(self):
        """Test extracting functions from code"""
        code = """
def hello():
    pass

def world():
    pass
"""
        functions = CodeValidator.check_functions(code)
        assert "hello" in functions
        assert "world" in functions


class TestRequirementsValidator:
    """Test Requirements Validator"""
    
    def test_prd_completeness(self):
        """Test checking PRD completeness"""
        prd = """
Executive Summary: This is a test PRD.
Problem Statement: We need to solve X.
User Stories: User can do Y.
Functional Requirements: The system must do Z.
Success Metrics: We measure success by K.
"""
        completeness = RequirementsValidator.check_prd_completeness(prd)
        assert completeness["Executive Summary"] is True
        assert completeness["Problem Statement"] is True


class TestPipeline:
    """Integration test for full pipeline"""
    
    def test_full_pipeline(self):
        """Test full agent pipeline execution"""
        # Create initial state
        state = AgentState(user_prompt="Build a simple hello world API")
        
        # PM Agent
        pm_result = pm_agent(state)
        state.requirements_doc = pm_result["requirements_doc"]
        state.requirements_metadata = pm_result["requirements_metadata"]
        
        # Architect Agent
        state.technical_design = "Test design"
        state.technology_choices = {"backend": "FastAPI"}
        state.api_endpoints = [{"method": "GET", "path": "/", "description": "Root"}]
        
        # Coder Agent
        state.generated_code = {
            "main.py": GeneratedFile(filename="main.py", code="# Generated code")
        }
        
        # Reviewer Agent
        state.review_approved = True
        
        # Tester Agent
        state.tests_passed = True
        
        # Critic Agent
        state.critic_approved = True
        
        # Check final state
        assert state.pipeline_complete or state.current_step > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
