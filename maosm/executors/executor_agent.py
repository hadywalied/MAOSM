import json
import uuid
from datetime import datetime

from qdrant_client import models

from maosm.llm.provider_factory import create_provider
from maosm.orchestrator.config import settings
from maosm.orchestrator.memory.qdrant_client import QdrantMemory
from maosm.orchestrator.tool_interfaces.fs_tool import FileSystemTool
from maosm.orchestrator.tool_interfaces.shell_tool import ShellTool


class ExecutorAgent:
    """
    The Executor Agent is responsible for carrying out a single, atomic task.
    """
    def __init__(self, task: dict, memory: QdrantMemory, working_directory: str = None, constraints: list[str] = None):
        self.task = task
        self.memory = memory
        self.working_directory = working_directory or "."
        self.constraints = constraints or []
        self.fs_tool = FileSystemTool(root_dir=self.working_directory)
        self.shell_tool = ShellTool(cwd=self.working_directory)
        
        # Initialize CLI coding assistants if enabled
        self.codex_tool = None
        self.claude_tool = None
        self.gemini_tool = None
        
        if settings.ENABLE_CODEX_CLI:
            try:
                from maosm.orchestrator.tool_interfaces.codex_cli_tool import CodexCLITool
                self.codex_tool = CodexCLITool(
                    working_directory=self.working_directory,
                    api_key=settings.OPENAI_API_KEY
                )
                self.codex_tool.setup_isolated_config()
                print(f"Codex CLI tool enabled for task {self.task.get('id')}")
            except Exception as e:
                print(f"Failed to initialize Codex CLI tool: {e}")
        
        if settings.ENABLE_CLAUDE_CODE:
            try:
                from maosm.orchestrator.tool_interfaces.claude_code_tool import ClaudeCodeTool
                self.claude_tool = ClaudeCodeTool(
                    working_directory=self.working_directory,
                    api_key=settings.ANTHROPIC_API_KEY
                )
                self.claude_tool.setup_isolated_config()
                print(f"Claude Code tool enabled for task {self.task.get('id')}")
            except Exception as e:
                print(f"Failed to initialize Claude Code tool: {e}")
        
        if settings.ENABLE_GEMINI_CLI:
            try:
                from maosm.orchestrator.tool_interfaces.gemini_cli_tool import GeminiCLITool
                self.gemini_tool = GeminiCLITool(
                    working_directory=self.working_directory,
                    api_key=settings.GOOGLE_API_KEY
                )
                self.gemini_tool.setup_isolated_config()
                print(f"Gemini CLI tool enabled for task {self.task.get('id')}")
            except Exception as e:
                print(f"Failed to initialize Gemini CLI tool: {e}")
        
        self.tools = {
            "read_file": {
                "callable": self.fs_tool.read_file,
                "description": "Reads the content of a file.",
                "args": {"path": "string"},
            },
            "write_file": {
                "callable": self.fs_tool.write_file,
                "description": "Writes content to a file. Overwrites if it exists.",
                "args": {"path": "string", "content": "string"},
            },
            "list_dir": {
                "callable": self.fs_tool.list_dir,
                "description": "Lists the contents of a directory.",
                "args": {"path": "string"},
            },
            "shell_command": {
                "callable": self.shell_tool.execute_command,
                "description": "Executes a shell command.",
                "args": {"command": "string"},
            },
        }

        # Add CLI assistant tools if enabled
        if self.gemini_tool:
            self.tools["gemini_assistant"] = {
                "callable": lambda task_description, timeout=None: self.gemini_tool.execute(
                    task_description,

                    timeout=timeout or settings.CLI_TOOL_TIMEOUT,
                    model="gemini-2.0-flash-exp"  # Auto-configure model
                ),
                "description": "**PRIMARY EXECUTOR**: Delegate all coding tasks to Gemini CLI. Use this for any code writing, debugging, or file operations. Gemini can access all tools and coordinate the work.",
                "args": {"task_description": "string", "timeout": "int (optional)"},
            }
        
        if self.codex_tool:
            self.tools["codex_assistant"] = {
                "callable": lambda task_description, timeout=None: self.codex_tool.execute(
                    task_description, 
                    timeout=timeout or settings.CLI_TOOL_TIMEOUT
                ),
                "description": "Delegate complex coding tasks to OpenAI Codex CLI. Use for multi-file refactoring, bug fixing, or code generation that requires deep reasoning.",
                "args": {"task_description": "string", "timeout": "int (optional)"},
            }
        
        if self.claude_tool:
            self.tools["claude_assistant"] = {
                "callable": lambda task_description, timeout=None: self.claude_tool.execute(
                    task_description,
                    timeout=timeout or settings.CLI_TOOL_TIMEOUT
                ),
                "description": "Delegate complex coding tasks to Claude Code CLI. Best for comprehensive refactoring, architecture changes, and tasks requiring best-in-class reasoning.",
                "args": {"task_description": "string", "timeout": "int (optional)"},
            }

        # Initialize LLM provider
        self.llm_provider = self._create_llm_provider()

    def _generate_tools_prompt(self) -> str:
        """Generates the tool listing part of the prompt."""
        prompt_parts = ["Available Tools:"]
        
        # If Gemini CLI is enabled, prioritize it
        if self.gemini_tool:
            prompt_parts.append("\n**PREFERRED TOOL**: Use 'gemini_assistant' for all coding tasks. It is your primary tool for execution.\n")
        
        for name, details in self.tools.items():
            arg_defs = ", ".join([f'{k}: {v}' for k, v in details["args"].items()])
            prompt_parts.append(f'- {name}({arg_defs})  # {details["description"]}')
        return "\n".join(prompt_parts)

    def _create_llm_provider(self):
        """Create the appropriate LLM provider based on settings."""
        if settings.LLM_PROVIDER == "lm_studio":
            return create_provider(
                "lm_studio",
                base_url=settings.LM_STUDIO_URL,
                default_model=settings.EXECUTOR_MODEL
            )
        elif settings.LLM_PROVIDER == "ollama":
            return create_provider(
                "ollama",
                base_url=settings.OLLAMA_URL,
                default_model=settings.EXECUTOR_MODEL
            )
        elif settings.LLM_PROVIDER == "mistral":
            return create_provider(
                "mistral",
                base_url=settings.MISTRAL_API_BASE_URL,
                api_key=settings.MISTRAL_API_KEY,
                default_model=settings.EXECUTOR_MODEL
            )
        elif settings.LLM_PROVIDER == "anthropic":
            return create_provider(
                "anthropic",
                api_key=settings.ANTHROPIC_API_KEY
            )
        elif settings.LLM_PROVIDER == "google":
            return create_provider(
                "google",
                api_key=settings.GOOGLE_API_KEY,
                default_model=settings.EXECUTOR_MODEL
            )
        else:
            raise ValueError(f"Unknown LLM provider: {settings.LLM_PROVIDER}")

    async def retrieve_context(self) -> str:
        """
        Retrieves relevant context from memory using the task's validation query or title.
        """
        query = self.task.get("validation_query") or self.task.get("title")
        print(f"Retrieving context for query: {query}")

        # Search in knowledge and episodic memory
        # This is a simplified retrieval strategy
        results = self.memory.search(
            collection_name="knowledge", # Assuming knowledge collection exists
            query_text=query,
            limit=3
        )

        context_parts = []
        for res in results:
            context_parts.append(f"- {res.payload.get('content', '')}")

        return "\n".join(context_parts) if context_parts else "No specific context found."

    async def call_llm(self, prompt: str) -> dict:
        """
        Calls the LLM to decide on the next action.
        """
        try:
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_provider.chat_completion(
                messages=messages,
                model=settings.EXECUTOR_MODEL,
                temperature=0.7,
                max_tokens=2000
            )

            # Extract content from response
            content = response['choices'][0]['message']['content']
            
            # Log the raw response for debugging
            print(f"LLM Response (first 200 chars): {content[:200]}")
            
            # Check if content is empty
            if not content or content.strip() == "":
                print("ERROR: LLM returned empty response")
                return {"action": "error", "reason": "LLM returned empty response"}
            
            # Try to parse as JSON
            try:
                return json.loads(content)
            except json.JSONDecodeError as je:
                # LLM might have wrapped JSON in markdown code blocks
                print(f"JSON parsing failed: {je}")
                print(f"Attempting to extract JSON from markdown...")
                
                # Try to extract JSON from markdown code blocks
                import re
                json_match = re.search(r'```(?:json)?\s*({.*?})\s*```', content, re.DOTALL)
                if json_match:
                    try:
                        return json.loads(json_match.group(1))
                    except json.JSONDecodeError:
                        pass
                
                print(f"ERROR: Could not parse LLM response as JSON. Response: {content}")
                return {"action": "error", "reason": f"Invalid JSON response: {str(je)}"}
                
        except Exception as e:
            print(f"LLM call failed with exception: {e}")
            return {"action": "error", "reason": str(e)}

    async def execute_tool(self, tool_name: str, tool_args: dict) -> str:
        """
        Executes a specified tool.
        """
        if tool_name not in self.tools:
            return f"Unknown tool: {tool_name}"

        try:
            tool_info = self.tools[tool_name]
            # Ensure all required args are present
            missing_args = [arg for arg in tool_info["args"] if arg not in tool_args]
            if missing_args:
                return f"Error: Missing arguments for tool {tool_name}: {', '.join(missing_args)}"

            return tool_info["callable"](**tool_args)
        except Exception as e:
            return f"Error executing tool {tool_name}: {e}"

    async def validate_task_output(self, summary: str, outcome: str) -> dict:
        """
        Validates the task output using the validation_query.
        Returns {"valid": True/False, "reason": str}
        """
        validation_query = self.task.get("validation_query")

        if not validation_query:
            # No validation query specified, assume valid
            return {"valid": True, "reason": "No validation query specified"}

        print(f"Validating output with query: {validation_query}")

        prompt = f"""
        You are a validation agent. Your job is to determine if a task was completed correctly.
        
        Task: {self.task.get('title')}
        Description: {self.task.get('description')}
        Validation Query: {validation_query}
        
        Task Outcome Summary: {summary}
        Outcome Status: {outcome}
        
        Based on the validation query, determine if the task was completed correctly.
        Respond with JSON:
        {{
            "valid": true or false,
            "reason": "explanation of why the task passed or failed validation"
        }}
        """

        try:
            messages = [{"role": "user", "content": prompt}]
            response = await self.llm_provider.chat_completion(
                messages=messages,
                model=settings.EXECUTOR_MODEL,
            )

            content = response['choices'][0]['message']['content']
            
            # Log validation response for debugging
            print(f"Validation Response (first 200 chars): {content[:200]}")
            
            # Check if content is empty
            if not content or content.strip() == "":
                print("ERROR: Validation LLM returned empty response")
                return {"valid": False, "reason": "Validation LLM returned empty response"}
            
            # Try to parse as JSON
            try:
                validation_result = json.loads(content)
                return validation_result
            except json.JSONDecodeError as je:
                # Try to extract JSON from markdown code blocks
                print(f"Validation JSON parsing failed: {je}")
                import re
                json_match = re.search(r'```(?:json)?\s*({.*?})\s*```', content, re.DOTALL)
                if json_match:
                    try:
                        return json.loads(json_match.group(1))
                    except json.JSONDecodeError:
                        pass
                
                print(f"ERROR: Could not parse validation response. Response: {content}")
                return {"valid": False, "reason": f"Validation JSON parse error: {str(je)}"}
                
        except Exception as e:
            print(f"Validation LLM call failed with exception: {e}")
            # If validation fails to run, assume invalid to be safe
            return {"valid": False, "reason": f"Validation error: {str(e)}"}

    async def execute(self, max_steps: int = 10) -> dict:
        """
        Executes the assigned task by carrying out a series of tool actions in a loop.
        """
        print(f"Executing task: {self.task.get('title')}")

        # 1. Retrieve context
        context = await self.retrieve_context()
        tools_prompt = self._generate_tools_prompt()

        scratchpad = []
        outcome = "unknown"
        summary = "No summary generated."
        artifacts = []
        step = 0

        while step < max_steps:
            step += 1
            print(f"--- Step {step} ---")

            # 2. Construct Prompt with Scratchpad
            scratchpad_str = "\n".join(scratchpad)
            prompt = f"""

You are an Executor Agent. Your task is: {self.task.get('title')}
Description: {self.task.get('description')}

IMPORTANT CONSTRAINTS:
{json.dumps(self.constraints, indent=2) if self.constraints else "None"}

You must respect these constraints when executing the task.

You have completed {step-1} of {max_steps} steps.

Constraints:
{self.constraints}

Context from Memory:
{context}

{tools_prompt}

Your previous steps (Thought, Action, Observation):
{scratchpad_str}

Based on the task and your progress, decide on the next step.
Respond with a JSON object containing:
- "thought": Your reasoning for the next action.
- "action": The tool to use (from the list) or "finish" if the task is complete.
- "args": The arguments for the tool, as a JSON object.
"""

            # 3. Call LLM
            response = await self.call_llm(prompt)
            action = response.get("action")
            args = response.get("args", {})
            thought = response.get("thought", "No thought provided.")

            print(f"Agent Thought: {thought}")
            scratchpad.append(f"Thought: {thought}")

            # 4. Execute Action
            if action == "finish" or action == "success":
                print("Agent Action: finish")
                outcome = "success"
                summary = thought # Use the final thought as the summary
                scratchpad.append("Action: finish")
                break
            elif action in self.tools:
                print(f"Agent Action: {action} with {args}")
                scratchpad.append(f"Action: {action}({json.dumps(args)})")
                tool_result = await self.execute_tool(action, args)

                # Truncate for prompt and logging
                tool_result_truncated = tool_result[:500]
                print(f"Tool Result: {tool_result_truncated}")
                scratchpad.append(f"Observation: {tool_result_truncated}")
            else:
                print(f"Unknown action: {action}")
                outcome = "failed"
                summary = f"Agent attempted an unknown action: {action}."
                scratchpad.append(f"Observation: Unknown action '{action}'")
                break # End on failure

            if step == max_steps:
                print("Max steps reached.")
                outcome = "failed"
                summary = "Task failed to complete within the maximum number of steps."
                break

        # 5. Validate and Record
        validation_result = await self.validate_task_output(summary, outcome)

        if not validation_result.get("valid", False):
            print(f"Validation FAILED: {validation_result.get('reason')}")
            outcome = "failed"
            summary += f" | Validation failed: {validation_result.get('reason')}"
        else:
            print(f"Validation PASSED: {validation_result.get('reason')}")

        await self.record_episodic_memory(
            summary,
            outcome,
            artifacts,
            validation_result=validation_result
        )

        result = {
            "task_id": self.task.get("id"),
            "status": "completed" if outcome == "success" else "failed",
            "summary": summary,
            "validation": validation_result,
        }

        print(f"Finished task: {self.task.get('title')} with outcome: {outcome}")
        return result

    async def record_episodic_memory(self, summary: str, outcome: str, artifacts: list, validation_result: dict = None):
        """
        Records the outcome of the task execution in the episodic memory.
        Stores the task execution in episodic memory (Qdrant).
        """
        print(f"Recording episodic memory for task {self.task.get('id')}")

        try:
            from datetime import timezone

            # Generate embedding from the summary
            embedding_text = f"{summary} {outcome}"
            # Assuming memory.embedding_service is available and has generate_embedding method
            embedding = self.memory.embedding_service.generate_embedding(embedding_text)

            # Store in Qdrant
            self.memory.client.upsert( # Changed to self.memory.client as per original pattern
                collection_name="episodic_memory_index", # Ensure this matches config
                points=[
                    models.PointStruct( # Using PointStruct for consistency
                        id=str(uuid.uuid4()), # Generate a new UUID for the point ID
                        vector=embedding,
                        payload={
                            "task_id": self.task["id"],
                            "summary": summary,
                            "outcome": outcome,
                            "artifacts": str(artifacts), # Convert list to string for payload
                            "validation": validation_result if validation_result else {},
                            "timestamp": datetime.now(timezone.utc).isoformat(), # Use timezone.utc
                        }
                    )
                ]
            )
            print(f"Episodic memory recorded for task {self.task['id']}")
        except Exception as e:
            print(f"Failed to record memory: {e}")

if __name__ == "__main__":
    import asyncio
    from unittest.mock import MagicMock

    sample_task = {
        "id": "task-001",
        "title": "Read the readme file",
        "description": "Find and read the content of the main README.md file.",
        "validation_query": "Does the output contain the text 'MAOSM'?"
    }

    # Mock memory for standalone run
    class MockMemory:
        def __init__(self):
            self.embedding_service = MagicMock()
            self.embedding_service.generate_embedding = MagicMock(return_value=[0.1, 0.2, 0.3])
            self.client = MagicMock()
            self.client.upsert = MagicMock()

        def search(self, **kwargs):
            return []

    # State for the mock LLM
    call_count = 0

    async def mock_call_llm(prompt: str) -> dict:
        """A more sophisticated mock to simulate a multi-step execution."""
        global call_count
        call_count += 1
        print(f"\n--- Mock LLM Call #{call_count} ---")

        if "list_dir" in prompt and call_count == 1:
            print("Deciding to list files...")
            return {
                "thought": "I need to find the README.md file. I will start by listing the files in the current directory.",
                "action": "list_dir",
                "args": {"path": "."}
            }
        elif "README.md" in prompt and "Observation" in prompt:
            print("Deciding to read the file...")
            return {
                "thought": "I have found the 'README.md' file. Now I will read its content.",
                "action": "read_file",
                "args": {"path": "README.md"}
            }
        else:
            print("Deciding to finish...")
            return {
                "thought": "I have successfully read the content of the README.md file, which seems to complete the task.",
                "action": "finish",
                "args": {}
            }

    async def main():
        # Mock the FileSystemTool to return predictable results
        mock_fs_tool = FileSystemTool()
        mock_fs_tool.list_dir = MagicMock(return_value="README.md\npyproject.toml")
        mock_fs_tool.read_file = MagicMock(return_value="# MAOSM\nThis is the project for the Multi-Agent Orchestrator.")

        # Create agent and inject mocks
        agent = ExecutorAgent(task=sample_task, memory=MockMemory())
        agent.call_llm = mock_call_llm
        agent.fs_tool = mock_fs_tool

        result = await agent.execute(max_steps=5)
        from rich import print
        print("--- Final Result ---")
        print(result)

    asyncio.run(main())
