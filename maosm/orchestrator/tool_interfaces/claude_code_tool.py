"""
Claude Code CLI tool wrapper.
Provides integration with Anthropic's Claude Code CLI for agentic coding assistance.
"""
from pathlib import Path
from typing import List, Dict, Any, Optional
import os
import logging

from maosm.orchestrator.tool_interfaces.base_cli_tool import BaseCLITool

logger = logging.getLogger(__name__)


class ClaudeCodeTool(BaseCLITool):
    """
    Wrapper for the Anthropic Claude Code CLI tool.
    
    Claude Code is an agentic coding assistant that can:
    - Analyze and refactor codebases
    - Fix bugs across multiple files
    - Generate documentation
    - Execute tests and fix failures
    - Use CLAUDE.md files for project-specific context
    
    Installation: npm install -g @anthropic/claude-code
    Requires: Claude Pro or Max subscription
    """
    
    def __init__(self, working_directory: str, api_key: Optional[str] = None):
        """
        Initialize Claude Code CLI tool.
        
        Args:
            working_directory: Directory where Claude will execute
            api_key: Anthropic API key (if not set in environment)
        """
        super().__init__("claude", working_directory)
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        
        if not self.api_key:
            logger.warning("ANTHROPIC_API_KEY not set. Claude Code CLI may fail without authentication.")
    
    def get_system_config_path(self) -> Path:
        """
        Return path to system Claude config directory.
        
        Returns:
            Path to ~/.claude
        """
        return Path.home() / ".claude"
    
    def get_cli_executable(self) -> str:
        """
        Return the Claude Code CLI executable name.
        
        Returns:
            "claude"
        """
        return "claude"
    
    def build_command(self, task_description: str, **kwargs) -> List[str]:
        """
        Build the Claude Code CLI command.
        
        Args:
            task_description: The coding task to execute
            **kwargs: Additional arguments:
                - non_interactive: bool (default: True) - Run in non-interactive mode
                - model: str (optional) - Specific model to use (e.g., "claude-3-7-sonnet")
                - auto_approve: bool (default: False) - Auto-approve changes
                
        Returns:
            Command list for subprocess execution
        """
        non_interactive = kwargs.get("non_interactive", True)
        model = kwargs.get("model")
        auto_approve = kwargs.get("auto_approve", False)
        
        command = [self.get_cli_executable()]
        
        # Add the task description
        command.append(task_description)
        
        # Add non-interactive flag
        if non_interactive:
            command.append("--non-interactive")
        
        # Auto-approve changes (use with caution!)
        if auto_approve:
            command.append("--yes")
        
        # Add model if specified
        if model:
            command.extend(["--model", model])
        
        return command
    
    def get_environment(self) -> Dict[str, str]:
        """
        Get environment variables for Claude Code CLI execution.
        
        Returns:
            Environment variables including ANTHROPIC_API_KEY
        """
        env = super().get_environment()
        
        # Set API key if available
        if self.api_key:
            env["ANTHROPIC_API_KEY"] = self.api_key
        
        # Point to isolated config
        env["CLAUDE_HOME"] = str(self.config_dir)
        
        return env
    
    def create_claude_md(self, instructions: str) -> bool:
        """
        Create a CLAUDE.md file in the working directory with project-specific instructions.
        
        Claude Code automatically reads CLAUDE.md files to understand project context,
        common commands, coding style, and other guidelines.
        
        Args:
            instructions: Content for the CLAUDE.md file
            
        Returns:
            True if file was created successfully
        """
        try:
            claude_md_path = self.working_directory / "CLAUDE.md"
            claude_md_path.write_text(instructions, encoding="utf-8")
            logger.info(f"Created CLAUDE.md at {claude_md_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to create CLAUDE.md: {e}")
            return False
    
    def parse_output(self, stdout: str, stderr: str, returncode: int) -> Dict[str, Any]:
        """
        Parse Claude Code CLI output.
        
        Args:
            stdout: Standard output
            stderr: Standard error
            returncode: Process return code
            
        Returns:
            Parsed result with Claude-specific information
        """
        result = super().parse_output(stdout, stderr, returncode)
        
        # Claude Code specific parsing
        # Look for success indicators
        if "completed successfully" in stdout.lower() or "done" in stdout.lower():
            result["status"] = "success"
        
        # Extract files modified
        # Claude Code typically lists changed files
        files_changed = []
        in_changes_section = False
        for line in stdout.split('\n'):
            if "modified:" in line.lower() or "created:" in line.lower() or "changed:" in line.lower():
                in_changes_section = True
            if in_changes_section and line.strip():
                # Extract file paths (heuristic)
                if any(ext in line for ext in ['.py', '.js', '.ts', '.java', '.cpp', '.md']):
                    parts = line.split()
                    for part in parts:
                        if '.' in part:
                            files_changed.append(part.strip())
        
        if files_changed:
            result["files_modified"] = list(set(files_changed))
        
        # Check for errors
        if "error:" in stdout.lower() or "error:" in stderr.lower():
            result["status"] = "failed"
        
        return result


# Convenience function
def create_claude_tool(
    working_directory: str,
    api_key: Optional[str] = None,
    claude_md_content: Optional[str] = None
) -> ClaudeCodeTool:
    """
    Factory function to create a ClaudeCodeTool instance.
    
    Args:
        working_directory: Working directory for the tool
        api_key: Optional Anthropic API key
        claude_md_content: Optional content for CLAUDE.md file
        
    Returns:
        Configured ClaudeCodeTool instance
    """
    tool = ClaudeCodeTool(working_directory, api_key)
    tool.setup_isolated_config()
    
    if claude_md_content:
        tool.create_claude_md(claude_md_content)
    
    return tool
