# MAOSM (Multi-Agent Orchestrator with Semantic Memory)

This directory contains the core source code for the MAOSM project.

## Overview

MAOSM is a Python-based system designed to enable small, local Language Models (LLMs) to execute complex, multi-stage tasks. It uses a Planner/Executor agent architecture where all state, context, and memory are managed through a local vector database (Qdrant) and a relational database (SQLite).

For a complete overview of the project's vision, goals, and architecture, please see the main [Product Requirements Document](../prd.md).

## Core Components

The `maosm` package is organized into the following key components:

### 1. `orchestrator/`

The central nervous system of the project. It is a **FastAPI** application that manages the entire workflow.

- **`main.py`**: The main FastAPI application entry point.
- **`router_plans.py`** and **`router_tasks.py`**: API endpoints for managing plans and tasks, including manual execution control (start/pause) and CRUD operations.
- **`scheduler.py`**: Logic for dispatching tasks to available executor agents. Only processes tasks from plans in `running` status - providing manual execution control.
- **`memory/`**: Contains clients and stores for interacting with the **Qdrant** vector database. This handles semantic, episodic, and knowledge memory.
- **`db/`**: Contains the **SQLite** client and schema for storing structured data like tasks, plans, and logs.
- **`tool_interfaces/`**: A collection of tools (e.g., file system, shell) exposed to agents via a secure API.

### 2. `planner/`

The component responsible for creating a detailed, hierarchical project plan from a high-level user goal.

- **`planner_agent.py`**: The main logic for the planner, which calls the LLM (via LM Studio/Ollama/Mistral) using the prompts defined in `prompts/`.
- **`prompts/`**: Contains the sophisticated prompt templates that guide the LLM's output.
- **`plan_to_tasks.py`**: A utility to break down the generated JSON plan into individual task records for the database.

### 3. `executors/`

Contains the logic for the agents that execute individual tasks.

- **`executor_agent.py`**: A generic agent that can claim a task, retrieve necessary context using semantic search, execute tools, and report the outcome.
- **`worker.py`**: The process that runs the executor agent loop.

### 4. `dashboard/`

A **Next.js** web application that provides the user interface for interacting with MAOSM.

- View all plans and their status
- Create new plans with goals, constraints, and working directories
- **Manually control execution** with Start/Pause buttons
- **Manage tasks**: Add, edit, and delete tasks inline
- Monitor task progress in real-time
- View task details, logs, and execution history

### 5. `llm/`

LLM provider abstractions supporting multiple backends:

- **`openai_compatible_provider.py`**: Works with LM Studio, Ollama, and Mistral
- Configurable via `.env` file with `LLM_PROVIDER` setting

---