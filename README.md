# MAOSM (Multi-Agent Orchestrator with Semantic Memory)

A production-ready system where a **Planner Agent** creates a full project plan and multiple **Executor Agents** carry it out using vector search, external tools, episodic memory, and constraints.

## Architecture

MAOSM uses a hierarchical agent architecture to break down complex goals into manageable tasks.

```mermaid
graph TD
    User[User] -->|Goal & Constraints| Dashboard
    Dashboard -->|API Request| Orchestrator
    
    subgraph "Orchestrator Layer"
        Orchestrator[FastAPI Server]
        Planner[Planner Agent]
        Scheduler[Task Scheduler]
        DB[(SQLite DB)]
    end
    
    subgraph "Execution Layer"
        Executor1[Executor Agent 1]
        Executor2[Executor Agent 2]
        Tools[Tools]
    end
    
    subgraph "Memory Layer"
        Qdrant[(Qdrant Vector DB)]
        Knowledge[Knowledge Memory]
        Episodic[Episodic Memory]
    end

    Orchestrator -->|Generate Plan| Planner
    Planner -->|Retrieve Context| Qdrant
    Planner -->|Store Plan| DB
    
    Orchestrator -->|Poll Tasks| Scheduler
    Scheduler -->|Dispatch Task| Executor1
    Scheduler -->|Dispatch Task| Executor2
    
    Executor1 -->|Use| Tools
    Executor1 -->|Retrieve/Store| Qdrant
    Executor2 -->|Use| Tools
```

## Features

-   **Hierarchical Planning**: Decomposes high-level goals into actionable tasks.
-   **Manual Execution Control**: Start and pause plan execution on demand - no automatic task dispatch.
-   **Task Management**: Add, edit, and delete tasks directly from the dashboard.
-   **Semantic Memory**: Uses Qdrant to store and retrieve knowledge and past episodes.
-   **Executor Agents**: Autonomous agents that execute tasks using tools (File System, Shell, etc.).
-   **Dashboard**: A Next.js-based UI to manage plans, tasks, and view logs.
-   **Local LLM Support**: Optimized for local models via LM Studio, Ollama, or Mistral.
-   **Working Directory**: Specify a dedicated workspace for agents to keep your project root clean.

## Prerequisites

-   **Python 3.11+**
-   **Node.js 18+** (for Dashboard)
-   **uv** (Python package manager)
-   **Qdrant** (Vector Database) - *Optional if using embedded mode, but recommended.*

## Setup Guide

1.  **Initialize Environment**:
    ```bash
    make init
    make install
    ```

2.  **Configure Environment**:
    Copy `.env.example` to `.env` and adjust settings.
    ```bash
    cp .env.example .env
    ```
    *Tip: Set `LLM_PROVIDER` to `lm_studio` or `ollama` for local inference.*

3.  **Run Backend Server**:
    ```bash
    make server
    ```
    The API will be available at `http://localhost:8000`.

4.  **Run Dashboard**:
    ```bash
    make dashboard
    ```
    The UI will be available at `http://localhost:3000`.

## Storage and Project Isolation

MAOSM uses **current working directory (CWD) based storage** by default. This means:

-   Each project directory has its own isolated database and vector store
-   Running MAOSM from different directories creates separate instances
-   Your plans, tasks, and knowledge are project-specific

**Storage Location**: `./storage/` in your current working directory

**Example**:
```bash
# Project A
cd /path/to/project-a
python launcher.py
# → Uses /path/to/project-a/storage/

# Project B
cd /path/to/project-b
python launcher.py
# → Uses /path/to/project-b/storage/
```

**Global Installation** (optional):
```bash
export MAOSM_STORAGE_DIR=~/.maosm
python launcher.py
# → Uses ~/.maosm/storage/ regardless of current directory
```

**Note**: The storage directory is where MAOSM keeps its internal state (database, Qdrant). This is separate from the "plan working directory" where agents execute tasks (configured per plan).

## Usage Example: Creating a Snake Game

Here is how you can use MAOSM to build a simple software project.

### 1. Create a Plan
1.  Open the Dashboard at `http://localhost:3000`.
2.  Click **\"New Plan\"**.
3.  **Goal**: \"Create a command-line Snake game in Python.\"
4.  **Constraints**:
    *   Use `curses` library.
    *   Single file implementation.
    *   Add comments explaining the code.
5.  **Working Directory**: `./projects/snake_game` (Agents will create files here).
6.  Click **\"Create Plan\"**.

### 2. Review and Edit Tasks
1.  The **Planner Agent** will break this down into tasks like:
    *   \"Research curses library basics\"
    *   \"Implement game loop and input handling\"
    *   \"Implement snake movement and collision logic\"
    *   \"Add scoring and game over screen\"
2.  Review the tasks in the plan details page.
3.  **Edit tasks** as needed:
    *   Hover over a task and click the **Edit** icon.
    *   Update the title or description.
    *   Click **Save**.
4.  **Add new tasks** if needed by clicking **\"+ Add Task\"**.
5.  **Delete unnecessary tasks** by hovering and clicking the **Delete** icon.

### 3. Start Execution
1.  Once you're satisfied with the plan, click the **\"Start\"** button at the top of the plan page.
2.  The **Scheduler** will assign tasks to **Executor Agents**.
3.  Watch the status of each task update in real-time on the dashboard.
4.  You can **Pause** execution at any time to make adjustments.

### 4. Verify Output
1.  Once all tasks are `completed`, check your working directory:
    ```bash
    ls projects/snake_game
    ```
2.  You should see a `snake.py` file (or similar).
3.  Run it:
    ```bash
    python projects/snake_game/snake.py
    ```

## Advanced: CLI Coding Assistants

MAOSM can integrate with external CLI-based coding assistants as specialized tools that executor agents can use to solve complex coding tasks.

### Supported Assistants

- **Codex CLI** - OpenAI's command-line coding assistant
- **Claude Code** - Anthropic's agentic coding tool with best-in-class reasoning
- **Gemini CLI** - Google's AI coding assistant with multimodal capabilities

### Installation

Each tool must be installed globally via npm:

```bash
# Install one or more:
npm install -g @openai/codex-cli
npm install -g @anthropic/claude-code
npm install -g @google/gemini-cli
```

### Configuration

Enable the tools in your `.env`:

```bash
# Enable Codex CLI
ENABLE_CODEX_CLI=True
OPENAI_API_KEY=sk-...

# Enable Claude Code CLI (requires Claude Pro/Max subscription)
ENABLE_CLAUDE_CODE=True
ANTHROPIC_API_KEY=sk-ant-...

# Enable Gemini CLI (free tier available)
ENABLE_GEMINI_CLI=True
GOOGLE_API_KEY=...
```

### How It Works

- Each CLI tool runs as a **subprocess** with isolated configuration
- Configuration files (`~/.codex`, `~/.claude`, etc.) are copied to the working directory
- Executor agents can delegate complex tasks to these assistants
- Changes are made directly in the working directory

### Example Use Case

**Task**: "Refactor the codebase to use async/await pattern"

The executor agent can choose to use the `claude_assistant` tool:

```json
{
  "action": "claude_assistant",
  "args": {
    "task_description": "Refactor all synchronous code to use async/await pattern. Ensure backward compatibility and update tests."
  }
}
```

Claude Code CLI will autonomously:
1. Analyze the codebase
2. Refactor the code across multiple files
3. Update relevant tests
4. The executor agent validates the changes

## Troubleshooting

-   **Server Timeout**: If plans take too long to generate, increase `LLM_TIMEOUT` in `maosm/orchestrator/config.py` or `.env`.
-   **JSON Errors**: If the LLM returns markdown, the system now automatically extracts the JSON.
-   **Mistral API Errors**: Remove the `mistralai/` prefix from model names in `.env` (use `codestral-latest` instead of `mistralai/codestral-latest`).
-   **Storage Cleanup**: To reset the database and memory, run:
    ```bash
    make clean-storage
    ```

## License

MIT
