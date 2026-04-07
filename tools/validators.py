"""
Validators - Validation utilities for code and requirements
"""

import json
from typing import Any, Dict, List, Tuple


class CodeValidator:
    """Validates generated code"""
    
    @staticmethod
    def validate_python_syntax(code: str) -> Tuple[bool, str]:
        """
        Validate Python code syntax
        
        Returns:
            (is_valid, error_message)
        """
        try:
            compile(code, "<string>", "exec")
            return True, ""
        except SyntaxError as e:
            return False, f"Syntax error at line {e.lineno}: {e.msg}"
    
    @staticmethod
    def check_imports(code: str) -> List[str]:
        """Extract all imports from code"""
        imports = []
        for line in code.split('\n'):
            line = line.strip()
            if line.startswith('import ') or line.startswith('from '):
                imports.append(line)
        return imports
    
    @staticmethod
    def check_functions(code: str) -> List[str]:
        """Extract function definitions"""
        functions = []
        for line in code.split('\n'):
            line = line.strip()
            if line.startswith('def '):
                func_name = line.split('(')[0].replace('def ', '')
                functions.append(func_name)
        return functions
    
    @staticmethod
    def validate_api_endpoints(endpoints: List[Dict]) -> Tuple[bool, List[str]]:
        """
        Validate API endpoint specification
        
        Returns:
            (is_valid, error_list)
        """
        errors = []
        valid_methods = {'GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS', 'HEAD'}
        
        for endpoint in endpoints:
            if 'method' not in endpoint:
                errors.append("Missing 'method' in endpoint")
            elif endpoint['method'] not in valid_methods:
                errors.append(f"Invalid HTTP method: {endpoint['method']}")
            
            if 'path' not in endpoint:
                errors.append("Missing 'path' in endpoint")
            elif not endpoint['path'].startswith('/'):
                errors.append(f"Path must start with '/': {endpoint['path']}")
        
        return len(errors) == 0, errors


class RequirementsValidator:
    """Validates requirement documents"""
    
    @staticmethod
    def check_prd_completeness(prd: str) -> Dict[str, bool]:
        """Check if PRD has required sections"""
        required_sections = [
            "Executive Summary",
            "Problem Statement",
            "User Stories",
            "Functional Requirements",
            "Success Metrics"
        ]
        
        completeness = {}
        prd_lower = prd.lower()
        
        for section in required_sections:
            completeness[section] = section.lower() in prd_lower
        
        return completeness
    
    @staticmethod
    def extract_requirements(prd: str) -> List[str]:
        """Extract individual requirements from PRD"""
        requirements = []
        
        for line in prd.split('\n'):
            line = line.strip()
            if line and (line.startswith('- ') or line.startswith('* ')):
                requirement = line.lstrip('- *').strip()
                if requirement:
                    requirements.append(requirement)
        
        return requirements


def validate_state(state: Any) -> Tuple[bool, List[str]]:
    """
    Validate AgentState for consistency
    
    Returns:
        (is_valid, error_list)
    """
    errors = []
    
    # Check required fields
    if not state.user_prompt:
        errors.append("user_prompt is required")
    
    # Progressive validation based on state
    if state.requirements_doc and not state.requirements_metadata:
        errors.append("requirements_metadata missing after PM agent")
    
    if state.technical_design and not state.api_endpoints:
        errors.append("api_endpoints missing after Architect agent")
    
    if state.generated_code and not state.generated_files_list:
        errors.append("generated_files_list missing after Coder agent")
    
    return len(errors) == 0, errors
