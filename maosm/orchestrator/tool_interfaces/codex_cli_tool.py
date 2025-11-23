"""
Codex CLI tool wrapper.
Provides integration with OpenAI's Codex CLI for agentic coding assistance.
"""
from pathlib import Path
from typing import List, Dict, Any, Optional
import os
import logging

from maosm.orchestrator.tool_interfaces.base_cli_tool import BaseCLITool

logger = logging.getLogger(__name__)


class CodexCLITool(BaseCLITool):
    """
    Wrapper for the OpenAI Codex CLI tool.
    
    The Codex CLI is a command-line coding assistant that can:
    - Read and modify code files
    - Execute commands
    - Debug and fix issues
    - Generate new code based on descriptions
    
    Installation: npm install -g @openai/codex-cli
    """
    
    def __init__(self, working_directory: str, api_key: Optional[str] = None):
        """
        Initialize Codex CLI tool.
        
        Args:
            working_directory: Directory where Codex will execute
            api_key: OpenAI API key (if not set in environment)
        """
        super().__init__("codex", working_directory)
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            logger.warning("OPENAI_API_KEY not set. Codex CLI may fail without authentication.")
    
    def get_system_config_path(self) -> Path:
        """
        Return path to system Codex config directory.
        
        Returns:
            Path to ~/.codex
        """
        return Path.home() / ".codex"
    
    def get_cli_executable(self) -> str:
        """
        Return the Codex CLI executable name.
        
        Returns:
            "codex"
        """
        return "codex"
    
    def build_command(self, task_description: str, **kwargs) -> List[str]:
        """
        Build the Codex CLI command.
        
        Args:
            task_description: The coding task to execute
            **kwargs: Additional arguments:
                - headless: bool (default: True) - Run in headless mode
                - model: str (optional) - Specific model to use
                
        Returns:
            Command list for subprocess execution
        """
        headless = kwargs.get("headless", True)
        model = kwargs.get("model")
        
        command = [self.get_cli_executable()]
        
        # Add the task description as the main argument
        command.append(task_description)
        
        # Add headless flag for non-interactive execution
        if headless:
            # Note: The actual flag may vary based on Codex CLI version
            # Common flags: --headless, --non-interactive, --batch
            command.append("--headless")
        
        # Add model if specified
        if model:
            command.extend(["--model", model])
        
        return command
    
    def get_environment(self) -> Dict[str, str]:
        """
        Get environment variables for Codex CLI execution.
        
        Returns:
            Environment variables including OPENAI_API_KEY
        """
        env = super().get_environment()
        
        # Set API key if available
        if self.api_key:
            env["OPENAI_API_KEY"] = self.api_key
        
        # Point to isolated config
        env["CODEX_HOME"] = str(self.config_dir)
        
        return env
    
    def parse_output(self, stdout: str, stderr: str, returncode: int) -> Dict[str, Any]:
        """
        Parse Codex CLI output.
        
        Args:
            stdout: Standard output
            stderr: Standard error
            returncode: Process return code
            
        Returns:
            Parsed result with additional Codex-specific information
        """
        result = super().parse_output(stdout, stderr, returncode)
        
        # Add Codex-specific parsing
        # Look for common patterns in output
        if "error" in stderr.lower() or "failed" in stderr.lower():
            result["status"] = "failed"
        
        # Extract file modifications if mentioned in output
        # This is a simple heuristic - adjust based on actual Codex CLI output
        files_mentioned = []
        for line in stdout.split('\n'):
            if any(keyword in line.lower() for keyword in ['modified', 'created', 'updated', 'wrote']):
                # Try to extract file path
                # This is a simplistic approach - may need refinement
                parts = line.split()
                for part in parts:
                    if '.' in part and '/' in part or '\\' in part:
                        files_mentioned.append(part)
        
        if files_mentioned:
            result["files_modified"] = list(set(files_mentioned))
        
        return result


# Convenience function for backward compatibility
def create_codex_tool(working_directory: str, api_key: Optional[str] = None) -> CodexCLITool:
    """
    Factory function to create a CodexCLITool instance.
    
    Args:
        working_directory: Working directory for the tool
        api_key: Optional OpenAI API key
        
    Returns:
        Configured CodexCLITool instance
    """
    tool = CodexCLITool(working_directory, api_key)
    tool.setup_isolated_config()
    return tool
