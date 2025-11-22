import subprocess


class ShellTool:
    """
    Tool for executing shell commands.
    """
    def __init__(self, cwd: str = "."):
        self.cwd = cwd

    def execute_command(self, command: str) -> str:
        """
        Executes a shell command and returns the output.
        """
        try:
            # Split command for safety if not using shell=True, but for general shell usage we might need shell=True
            # For security in a real app, we'd want to be very careful here.
            # Using shell=True to allow pipes and redirects, but this is risky if input is untrusted.
            # Given this is a local agent system, we assume some trust.

            result = subprocess.run(
                command,
                shell=True,
                cwd=self.cwd,
                capture_output=True,
                text=True,
                timeout=60 # 1 minute timeout
            )

            output = result.stdout
            if result.stderr:
                output += f"\nSTDERR:\n{result.stderr}"

            return output
        except subprocess.TimeoutExpired:
            return "Error: Command timed out."
        except Exception as e:
            return f"Error executing command: {e}"
