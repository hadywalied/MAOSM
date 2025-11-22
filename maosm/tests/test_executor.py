import pytest
from unittest.mock import AsyncMock
from maosm.executors.executor_agent import ExecutorAgent


@pytest.mark.asyncio
async def test_executor_agent_executes_task(qdrant_memory_instance, mocker):
    """
    Tests that the ExecutorAgent can execute a given task.
    """
    sample_task = {
        "id": "test-task-001",
        "title": "Test executor task",
        "description": "A task for testing purposes."
    }

    agent = ExecutorAgent(task=sample_task, memory=qdrant_memory_instance)

    # Mock the LLM call to prevent real HTTP requests
    mocker.patch.object(agent, 'call_llm', new_callable=AsyncMock)
    agent.call_llm.return_value = {
        "thought": "This is a test thought.",
        "action": "finish",
        "args": {}
    }

    result = await agent.execute()

    assert result is not None
    assert isinstance(result, dict)
    assert result["task_id"] == "test-task-001"
    assert result["status"] == "completed"
    assert "summary" in result
