from fastapi import APIRouter

router = APIRouter(
    prefix="/tools",
    tags=["Tools"],
)

from maosm.orchestrator.tool_interfaces.docker_tool import DockerTool
from maosm.orchestrator.tool_interfaces.file_edit_tool import FileEditTool
from maosm.orchestrator.tool_interfaces.fs_tool import FileSystemTool
from maosm.orchestrator.tool_interfaces.git_tool import GitTool
from maosm.orchestrator.tool_interfaces.shell_tool import ShellTool

# Initialize tools
tools_registry = {
    "fs": FileSystemTool(),
    "shell": ShellTool(),
    "git": GitTool(),
    "docker": DockerTool(),
    "file_edit": FileEditTool(),
}

@router.post("/execute/{tool_name}")
async def execute_tool(tool_name: str, payload: dict):
    """
    Execute a given tool with a payload.
    """
    tool = tools_registry.get(tool_name)
    if not tool:
        return {"error": f"Tool '{tool_name}' not found. Available tools: {list(tools_registry.keys())}"}

    command = payload.get("command")
    args = payload.get("args", {})

    if not command:
        return {"error": "Payload must contain 'command'"}

    try:
        result = tool.execute(command, args)
        return result
    except Exception as e:
        return {"error": f"Tool execution failed: {str(e)}"}
