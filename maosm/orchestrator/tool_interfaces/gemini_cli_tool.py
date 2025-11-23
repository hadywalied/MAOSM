"""
Gemini CLI tool wrapper.
Provides integration with Google's Gemini CLI for agentic coding assistance.
"""
from pathlib import Path
from typing import List, Dict, Any, Optional
import os
import logging

from maosm.orchestrator.tool_interfaces.base_cli_tool import BaseCLITool

logger = logging.getLogger(__name__)


class GeminiCLITool(BaseCLITool):
    """
    Wrapper for the Google Gemini CLI tool.
    
    Gemini CLI is an AI-powered command-line assistant that can:
    - Write and debug code
    - Generate unit tests
    - Explain code and architecture
    - Execute commands and troubleshoot
    - Process multimodal inputs (images, PDFs)
    - Integrate with MCP (Model Context Protocol) servers
    
    Installation: npm install -g @google/gemini-cli
    Free tier available with Google account
    """
    
    def __init__(self, working_directory: str, api_key: Optional[str] = None):
        """
        Initialize Gemini CLI tool.
        
        Args:
            working_directory: Directory where Gemini will execute
            api_key: Google API key (if not set in environment)
        """
        super().__init__("gemini", working_directory)
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        
        if not self.api_key:
            logger.info(
                "GOOGLE_API_KEY not set. Gemini CLI will use authentication "
                "from your Google account if configured."
            )
    
    def get_system_config_path(self) -> Path:
        """
        Return path to system Gemini config directory.
        
        Returns:
            Path to ~/.gemini
        """
        return Path.home() / ".gemini"
    
    def get_cli_executable(self) -> str:
        """
        Return the Gemini CLI executable name.
        
        Returns:
            "gemini"
        """
        return "gemini"
    
    def build_command(self, task_description: str, **kwargs) -> List[str]:
        """
        Build the Gemini CLI command.
        
        Args:
            task_description: The task to execute
            **kwargs: Additional arguments:
                - non_interactive: bool (default: True) - Run in non-interactive mode
                - model: str (optional) - Specific model (e.g., "gemini-2.5-pro")
                - stream: bool (default: False) - Stream output
                
        Returns:
            Command list for subprocess execution
        """
        non_interactive = kwargs.get("non_interactive", True)
        model = kwargs.get("model")
        stream = kwargs.get("stream", False)
        
        command = [self.get_cli_executable()]
        
        # Add the task description
        command.append(task_description)
        
        # Add non-interactive/batch mode flag
        if non_interactive:
            # Gemini CLI uses --batch or --non-interactive
            command.append("--batch")
        
        # Disable streaming for consistent output
        if not stream:
            command.append("--no-stream")
        
        # Add model if specified
        if model:
            command.extend(["--model", model])
        
        return command
    
    def get_environment(self) -> Dict[str, str]:
        """
        Get environment variables for Gemini CLI execution.
        
        Returns:
            Environment variables including GOOGLE_API_KEY
        """
        env = super().get_environment()
        
        # Set API key if available
        if self.api_key:
            env["GOOGLE_API_KEY"] = self.api_key
        
        # Point to isolated config
        # Gemini CLI may use different env var names
        env["GEMINI_HOME"] = str(self.config_dir)
        
        return env
    
    def parse_output(self, stdout: str, stderr: str, returncode: int) -> Dict[str, Any]:
        """
        Parse Gemini CLI output.
        
        Args:
            stdout: Standard output
            stderr: Standard error
            returncode: Process return code
            
        Returns:
            Parsed result with Gemini-specific information
        """
        result = super().parse_output(stdout, stderr, returncode)
        
        # Gemini CLI specific parsing
        # Look for completion indicators
        if "task completed" in stdout.lower() or "successfully" in stdout.lower():
            result["status"] = "success"
        
        # Extract files modified
        files_modified = []
        for line in stdout.split('\n'):
            if any(keyword in line.lower() for keyword in ['created', 'modified', 'updated', 'wrote to']):
                # Extract file paths
                parts = line.split()
                for part in parts:
                    # Simple heuristic for file paths
                    if '.' in part and (part.endswith('.py') or part.endswith('.js') or 
                                       part.endswith('.ts') or part.endswith('.md') or
                                       part.endswith('.java') or part.endswith('.cpp')):
                        files_modified.append(part.strip('`\'\"'))
        
        if files_modified:
            result["files_modified"] = list(set(files_modified))
        
        # Check for errors
        if "error" in stderr.lower() or "failed" in stderr.lower():
            result["status"] = "failed"
        
        # Check if authentication is needed
        if "authentication" in stdout.lower() or "login" in stdout.lower():
            result["status"] = "failed"
            result["error"] = "Gemini CLI requires authentication. Run 'gemini auth' first."
        
        return result


# Convenience function
def create_gemini_tool(working_directory: str, api_key: Optional[str] = None) -> GeminiCLITool:
    """
    Factory function to create a GeminiCLITool instance.
    
    Args:
        working_directory: Working directory for the tool
        api_key: Optional Google API key
        
    Returns:
        Configured GeminiCLITool instance
    """
    tool = GeminiCLITool(working_directory, api_key)
    tool.setup_isolated_config()
    return tool
