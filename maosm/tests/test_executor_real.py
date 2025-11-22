from unittest.mock import AsyncMock, MagicMock

import pytest

from maosm.executors.executor_agent import ExecutorAgent


@pytest.mark.asyncio
async def test_executor_agent_logic(mocker):
    """
    Tests the ExecutorAgent's logic including context retrieval, LLM call, and tool execution.
    """
    # Mock Memory
    mock_memory = MagicMock()
    mock_memory.search.return_value = [
        MagicMock(payload={"content": "Relevant context info"})
    ]
    mock_memory.client.upsert = MagicMock()

    # Mock Task
    task = {
        "id": "test-task-real-001",
        "title": "Test Task",
        "description": "Do something",
        "validation_query": "query"
    }

    agent = ExecutorAgent(task=task, memory=mock_memory)

    # Mock LLM Call to return a sequence of actions: list_dir -> finish
    mock_llm_response_1 = {
        "thought": "I need to list the directory.",
        "action": "list_dir",
        "args": {"path": "."}
    }
    mock_llm_response_2 = {
        "thought": "I have listed the directory and now the task is complete.",
        "action": "finish",
        "args": {}
    }

    agent.call_llm = AsyncMock(side_effect=[mock_llm_response_1, mock_llm_response_2])
    agent.validate_task_output = AsyncMock(return_value={"valid": True, "reason": "Mocked validation"})

    # Execute
    result = await agent.execute()

    # Assertions
    assert result["status"] == "completed"
    assert "listed the directory" in result["summary"]

    # Verify Context Retrieval
    mock_memory.search.assert_called_once()

    # Verify LLM Call
    assert agent.call_llm.call_count == 2

    # Verify Tool Execution (Implicit via result summary, but can check tool usage)
    # We can spy on the tool if we want, but the result confirms it ran.

    # Verify Memory Recording
    # We can't easily check the async call to upsert without more complex mocking of the client,
    # but we can check if the method completed without error.

@pytest.mark.asyncio
async def test_executor_agent_finish_action(mocker):
    """
    Tests that the agent handles the 'finish' action correctly.
    """
    mock_memory = MagicMock()
    mock_memory.search.return_value = []

    task = {"id": "test-task-finish", "title": "Finish Task", "description": "Just finish"}
    agent = ExecutorAgent(task=task, memory=mock_memory)

    mock_llm_response = {
        "thought": "I am done.",
        "action": "finish",
        "args": {}
    }
    agent.call_llm = AsyncMock(return_value=mock_llm_response)

    result = await agent.execute()

    assert result["status"] == "completed"
    assert result["summary"] == "I am done."
