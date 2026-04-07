"""
File Generation Tool - Generate and save code files
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional
from graph.state import GeneratedFile


class FileGenerator:
    """
    Generates and saves code files to disk
    """
    
    def __init__(self, output_dir: str = "./generated_code"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def save_files(self, generated_code: Dict[str, GeneratedFile]) -> Dict[str, str]:
        """
        Save generated files to disk
        
        Returns:
            Dict mapping filename to absolute path
        """
        saved_files = {}
        
        for filename, file_obj in generated_code.items():
            file_path = self.output_dir / filename
            
            # Create parent directories if needed
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write file
            with open(file_path, "w") as f:
                f.write(file_obj.code)
            
            saved_files[filename] = str(file_path.absolute())
        
        return saved_files
    
    def create_directory_structure(self, structure: Dict[str, any]) -> None:
        """
        Create directory structure from specification
        
        Example:
            structure = {
                "app": {
                    "models": {},
                    "routes": {},
                    "utils": {}
                },
                "tests": {},
                "config.py": None
            }
        """
        def _create_structure(base_path: Path, spec: Dict):
            for key, value in spec.items():
                path = base_path / key
                
                if value is None:  # File
                    path.touch()
                else:  # Directory
                    path.mkdir(exist_ok=True)
                    if isinstance(value, dict):
                        _create_structure(path, value)
        
        _create_structure(self.output_dir, structure)
    
    def read_file(self, filename: str) -> Optional[str]:
        """Read a generated file"""
        file_path = self.output_dir / filename
        
        if file_path.exists():
            with open(file_path, "r") as f:
                return f.read()
        
        return None
    
    def list_files(self) -> list:
        """List all generated files"""
        return [str(p.relative_to(self.output_dir)) for p in self.output_dir.rglob("*") if p.is_file()]
    
    def create_project_info(self, state) -> None:
        """Create project info file"""
        info = {
            "user_request": state.user_prompt,
            "user_id": state.user_id,
            "timestamp": state.timestamp_created.isoformat(),
            "technology_stack": state.technology_choices,
            "api_endpoints": state.api_endpoints,
            "execution_history": state.execution_history
        }
        
        info_path = self.output_dir / "PROJECT_INFO.json"
        with open(info_path, "w") as f:
            json.dump(info, f, indent=2)


# Singleton instance
_generator = None


def get_generator(output_dir: str = "./generated_code") -> FileGenerator:
    """Get or create generator instance"""
    global _generator
    if _generator is None:
        _generator = FileGenerator(output_dir)
    return _generator
