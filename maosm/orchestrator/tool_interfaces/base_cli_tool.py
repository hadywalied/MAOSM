"""
Base class for CLI-based coding assistant tools.
Provides common functionality for running CLI tools as subprocesses with isolated configurations.
"""
import os
import shutil
import subprocess
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


class BaseCLITool(ABC):
    """
    Abstract base class for CLI-based coding assistants.
    
    Handles:
    - Configuration isolation (copying ~/.tool to working_dir/.tool)
    - Subprocess execution with timeout
    - Output capture and parsing
    - Error handling
    """
    
    def __init__(self, cli_name: str, working_directory: str):
        """
        Initialize the CLI tool wrapper.
        
        Args:
            cli_name: Name of the CLI tool (e.g., "codex", "claude", "gemini")
            working_directory: Working directory where the tool will execute
        """
        self.cli_name = cli_name
        self.working_directory = Path(working_directory).resolve()
        self.config_dir = self.working_directory / f".{cli_name}"
        self.is_config_isolated = False
        
        # Ensure working directory exists
        self.working_directory.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Initialized {cli_name} CLI tool with working directory: {self.working_directory}")
    
    @abstractmethod
    def get_system_config_path(self) -> Path:
        """
        Return path to the system-wide config directory for this CLI tool.
        
        Returns:
            Path to system config (e.g., ~/.codex, ~/.claude)
        """
        pass
    
    @abstractmethod
    def get_cli_executable(self) -> str:
        """
        Return the name/path of the CLI executable.
        
        Returns:
            CLI executable name (e.g., "codex", "claude", "gemini")
        """
        pass
    
    @abstractmethod
    def build_command(self, task_description: str, **kwargs) -> List[str]:
        """
        Build the command to execute the CLI tool.
        
        Args:
            task_description: The task to execute
            **kwargs: Additional tool-specific arguments
            
        Returns:
            List of command arguments (e.g., ["codex", "fix bugs", "--headless"])
        """
        pass
    
    def check_cli_installed(self) -> bool:
        """
        Check if the CLI tool is installed and accessible.
        
        Returns:
            True if the CLI is installed, False otherwise
        """
        try:
            result = subprocess.run(
                [self.get_cli_executable(), "--version"],
                capture_output=True,
                timeout=5,
                text=True
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
            return False
    
    def setup_isolated_config(self, force: bool = False) -> bool:
        """
        Copy system config to working directory for isolated execution.
        
        Args:
            force: If True, overwrite existing isolated config
            
        Returns:
            True if config was set up successfully, False otherwise
        """
        if self.is_config_isolated and not force:
            logger.debug(f"Config already isolated for {self.cli_name}")
            return True
        
        system_config = self.get_system_config_path()
        
        if not system_config.exists():
            logger.warning(
                f"System config not found at {system_config}. "
                f"The {self.cli_name} CLI may not be configured."
            )
            # Create empty config dir to avoid issues
            self.config_dir.mkdir(parents=True, exist_ok=True)
            self.is_config_isolated = True
            return True
        
        try:
            # Remove existing isolated config if forcing
            if force and self.config_dir.exists():
                shutil.rmtree(self.config_dir)
            
            # Copy system config to working directory
            if not self.config_dir.exists():
                shutil.copytree(system_config, self.config_dir)
                logger.info(f"Copied {system_config} to {self.config_dir}")
            
            self.is_config_isolated = True
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup isolated config for {self.cli_name}: {e}")
            return False
    
    def cleanup_config(self) -> bool:
        """
        Remove isolated config directory.
        
        Returns:
            True if cleanup was successful, False otherwise
        """
        try:
            if self.config_dir.exists():
                shutil.rmtree(self.config_dir)
                logger.info(f"Cleaned up isolated config at {self.config_dir}")
                self.is_config_isolated = False
            return True
        except Exception as e:
            logger.error(f"Failed to cleanup config for {self.cli_name}: {e}")
            return False
    
    def get_environment(self) -> Dict[str, str]:
        """
        Get environment variables for subprocess execution.
        Override this to set tool-specific environment variables.
        
        Returns:
            Dictionary of environment variables
        """
        env = os.environ.copy()
        # Point HOME to working directory to use isolated config
        env["HOME"] = str(self.working_directory)
        return env
    
    def parse_output(self, stdout: str, stderr: str, returncode: int) -> Dict[str, Any]:
        """
        Parse CLI tool output into a standardized format.
        Override this for tool-specific parsing logic.
        
        Args:
            stdout: Standard output from the CLI
            stderr: Standard error from the CLI
            returncode: Process return code
            
        Returns:
            Parsed result dictionary
        """
        success = returncode == 0
        
        return {
            "status": "success" if success else "failed",
            "output": stdout,
            "error": stderr if stderr else None,
            "returncode": returncode,
        }
    
    def execute(
        self,
        task_description: str,
        timeout: int = 300,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute the CLI tool with the given task description.
        
        Args:
            task_description: Description of the task to execute
            timeout: Timeout in seconds (default: 300 = 5 minutes)
            **kwargs: Additional tool-specific arguments
            
        Returns:
            Dictionary with execution results:
            {
                "status": "success" | "failed",
                "output": str,
                "error": Optional[str],
                "returncode": int,
            }
        """
        # Check if CLI is installed
        if not self.check_cli_installed():
            return {
                "status": "failed",
                "output": "",
                "error": f"{self.cli_name} CLI is not installed or not accessible",
                "returncode": -1,
            }
        
        # Setup isolated config if not already done
        if not self.is_config_isolated:
            if not self.setup_isolated_config():
                return {
                    "status": "failed",
                    "output": "",
                    "error": f"Failed to setup isolated config for {self.cli_name}",
                    "returncode": -1,
                }
        
        # Build command
        command = self.build_command(task_description, **kwargs)
        env = self.get_environment()
        
        logger.info(f"Executing {self.cli_name}: {' '.join(command)}")
        logger.debug(f"Working directory: {self.working_directory}")
        
        try:
            result = subprocess.run(
                command,
                cwd=str(self.working_directory),
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            logger.debug(f"{self.cli_name} completed with return code: {result.returncode}")
            
            # Parse and return output
            return self.parse_output(result.stdout, result.stderr, result.returncode)
            
        except subprocess.TimeoutExpired:
            error_msg = f"{self.cli_name} execution timed out after {timeout} seconds"
            logger.error(error_msg)
            return {
                "status": "failed",
                "output": "",
                "error": error_msg,
                "returncode": -1,
            }
        except Exception as e:
            error_msg = f"Failed to execute {self.cli_name}: {str(e)}"
            logger.error(error_msg)
            return {
                "status": "failed",
                "output": "",
                "error": error_msg,
                "returncode": -1,
            }
