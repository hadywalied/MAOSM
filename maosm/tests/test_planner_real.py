import json
from unittest.mock import AsyncMock, MagicMock

import httpx
import pytest

from maosm.planner.planner_agent import PlannerAgent


@pytest.mark.asyncio
async def test_planner_agent_logic(mocker):
    """
    Tests the PlannerAgent's logic including context retrieval, LLM call, and plan storage.
    """
    # Mock Memory
    mock_memory = MagicMock()
    mock_memory.search.side_effect = [
        [MagicMock(payload={"content": "Knowledge info"})], # Knowledge
        [MagicMock(payload={"summary": "Episode info", "outcome": "success"})] # Episodic
    ]
    mock_qdrant_client = MagicMock()
    mock_memory.get_client.return_value = mock_qdrant_client
    mock_memory.embedding_service.generate_embedding.return_value = [0.1, 0.2, 0.3]


    agent = PlannerAgent(memory=mock_memory)

    # Mock LLM Call
    mock_plan = {
        "id": "plan-mock-001",
        "name": "Test Goal",
        "tasks": ["Task 1", "Task 2"]
    }

    # Mock httpx.AsyncClient as a context manager
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{"message": {"content": json.dumps(mock_plan)}}]
    }

    mock_client = AsyncMock()
    mock_client.post.return_value = mock_response
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    mocker.patch("httpx.AsyncClient", return_value=mock_client)

    # Execute
    plan = await agent.generate_plan("Test Goal")

    # Assertions
    assert plan["id"] == "plan-mock-001"

    # Verify Context Retrieval
    assert mock_memory.search.call_count == 2 # Knowledge + Episodic

    # Verify Plan Storage
    mock_qdrant_client.upsert.assert_called_once()

@pytest.mark.asyncio
async def test_planner_agent_fallback(mocker):
    """
    Tests that the agent falls back to a sample plan on error.
    """
    mock_memory = MagicMock()
    mock_memory.search.return_value = []
    mock_memory.client.upsert = MagicMock()
    mock_memory.embedding_service.generate_embedding.return_value = [0.1, 0.2, 0.3]


    agent = PlannerAgent(memory=mock_memory)

    # Mock httpx to raise error
    mock_client = AsyncMock()
    # httpx.RequestError requires a request object, but we can mock it or use a simpler exception if the code caught Exception
    # The code catches (httpx.RequestError, httpx.HTTPStatusError, json.JSONDecodeError)
    # Let's use httpx.RequestError with a mock request
    mock_request = MagicMock()
    mock_client.post.side_effect = httpx.RequestError("LLM Error", request=mock_request)
    mock_client.__aenter__.return_value = mock_client
    mock_client.__aexit__.return_value = None

    mocker.patch("httpx.AsyncClient", return_value=mock_client)

    plan = await agent.generate_plan("Test Goal")

    assert plan is not None
    assert "name" in plan
    assert "phases" in plan
    assert isinstance(plan["phases"], list)
    assert len(plan["phases"]) > 0
    assert "id" in plan
